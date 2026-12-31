from functools import wraps

from azure.identity import ManagedIdentityCredential
from azure.keyvault.secrets import SecretClient
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from flask_login import LoginManager, login_user, logout_user, current_user
import msal
from werkzeug.security import check_password_hash, generate_password_hash
from models import db, Product, Post, Contact, Admin
import os
import secrets


def read_key_vault_secret(vault_name, secret_name):
    if not vault_name:
        raise RuntimeError('KEY_VAULT_NAME is required when Key Vault is enabled')

    client = SecretClient(
        vault_url=f'https://{vault_name}.vault.azure.net',
        credential=ManagedIdentityCredential(),
    )
    result = client.get_secret(secret_name)
    if not result.value:
        raise RuntimeError(f'Key Vault secret {secret_name!r} is empty')
    return result.value


def resolve_session_secret(explicit_secret, vault_name, secret_name):
    if explicit_secret:
        return explicit_secret
    if vault_name:
        return read_key_vault_secret(vault_name, secret_name)
    return secrets.token_hex(32)


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///carved_rock.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SSO_ENABLED'] = os.environ.get('SSO_ENABLED', 'false').lower() == 'true'
app.config['ENTRA_TENANT_ID'] = os.environ.get('ENTRA_TENANT_ID')
app.config['ENTRA_CLIENT_ID'] = os.environ.get('ENTRA_CLIENT_ID')
app.config['ENTRA_REDIRECT_URI'] = os.environ.get('ENTRA_REDIRECT_URI')
app.config['PUBLIC_BASE_URL'] = os.environ.get('PUBLIC_BASE_URL')
app.config['KEY_VAULT_NAME'] = os.environ.get('KEY_VAULT_NAME')
app.config['KEY_VAULT_SECRET_NAME'] = os.environ.get('KEY_VAULT_SECRET_NAME', 'entra-client-secret')
app.config['KEY_VAULT_SESSION_SECRET_NAME'] = os.environ.get(
    'KEY_VAULT_SESSION_SECRET_NAME',
    'flask-session-secret',
)
app.config['ENTRA_CLIENT_SECRET'] = os.environ.get('ENTRA_CLIENT_SECRET')
app.config['SECRET_KEY'] = resolve_session_secret(
    os.environ.get('SECRET_KEY'),
    app.config['KEY_VAULT_NAME'],
    app.config['KEY_VAULT_SESSION_SECRET_NAME'],
)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'admin_login'


def read_entra_client_secret():
    secret = app.config.get('ENTRA_CLIENT_SECRET')
    if secret:
        return secret

    return read_key_vault_secret(
        app.config['KEY_VAULT_NAME'],
        app.config['KEY_VAULT_SECRET_NAME'],
    )


def get_msal_app():
    required = ('ENTRA_TENANT_ID', 'ENTRA_CLIENT_ID', 'ENTRA_REDIRECT_URI')
    missing = [name for name in required if not app.config.get(name)]
    if missing:
        raise RuntimeError(f'Missing Entra configuration: {", ".join(missing)}')

    return msal.ConfidentialClientApplication(
        app.config['ENTRA_CLIENT_ID'],
        authority=f"https://login.microsoftonline.com/{app.config['ENTRA_TENANT_ID']}",
        client_credential=read_entra_client_secret(),
    )


def admin_is_authenticated():
    if app.config['SSO_ENABLED']:
        return bool(session.get('entra_user'))
    return current_user.is_authenticated


def admin_identity():
    if app.config['SSO_ENABLED']:
        return session.get('entra_user', {})
    if current_user.is_authenticated:
        return {'name': current_user.username, 'username': current_user.username}
    return {}


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not admin_is_authenticated():
            if app.config['SSO_ENABLED']:
                return redirect(url_for('entra_login', next=request.path))
            return login_manager.unauthorized()
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def identity_context():
    identity = admin_identity()
    return {
        'admin_is_authenticated': admin_is_authenticated(),
        'admin_display_name': identity.get('name') or identity.get('username') or 'Manager',
    }


# Initialize database on app startup
@app.before_request
def initialize_database():
    """Initialize database tables and sample data on first request"""
    if not hasattr(app, 'db_initialized'):
        with app.app_context():
            db.create_all()

            # Check if data already exists
            if not Product.query.first():
                # Sample products
                products = [
                    Product(name='Carabiners Pro', description='Professional carabiners for rock climbing',
                           price=49.99, category='Carabiners', image_url='https://placehold.co/300x300/34323f/ffffff?text=Carabiners', in_stock=True),
                    Product(name='Ice Axes Bundle', description='Complete ice climbing axes set',
                           price=199.99, category='Ice Axes', image_url='https://placehold.co/300x300/34323f/ffffff?text=Ice+Axes', in_stock=True),
                    Product(name='Climbing Rope 50m', description='High-quality climbing rope 50 meters',
                           price=89.99, category='Ropes', image_url='https://placehold.co/300x300/34323f/ffffff?text=Climbing+Rope', in_stock=True),
                ]

                # Sample posts
                posts = [
                    Post(title='Carabiners for Diwali Sale',
                        content='Get 20% off on all carabiners this season. Professional grade equipment at unbeatable prices.',
                        image_url='https://placehold.co/600x400/34323f/ffffff?text=Carabiner+Sale'),
                    Post(title='Ice Axes On Sale',
                        content='Premium ice climbing equipment now available. Perfect for winter climbing season.',
                        image_url='https://placehold.co/600x400/34323f/ffffff?text=Ice+Axes+Sale'),
                ]

                for product in products:
                    db.session.add(product)
                for post in posts:
                    db.session.add(post)

            if not Admin.query.first() and not app.config['SSO_ENABLED']:
                db.session.add(Admin(
                    username=os.environ.get('ADMIN_USERNAME', 'admin'),
                    password=generate_password_hash(os.environ.get('ADMIN_PASSWORD', 'changeme123')),
                ))

            db.session.commit()

            app.db_initialized = True

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Admin, int(user_id))

def init_db(app):
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()

        # Check if data already exists
        if Product.query.first():
            return

        # Sample products
        products = [
            Product(name='Carabiners Pro', description='Professional carabiners for rock climbing',
                   price=49.99, category='Carabiners', image_url='/static/images/carabiner.jpg', in_stock=True),
            Product(name='Ice Axes Bundle', description='Complete ice climbing axes set',
                   price=199.99, category='Ice Axes', image_url='/static/images/ice-axe.jpg', in_stock=True),
            Product(name='Climbing Rope 50m', description='High-quality climbing rope 50 meters',
                   price=89.99, category='Ropes', image_url='/static/images/rope.jpg', in_stock=True),
        ]

        # Sample posts
        posts = [
            Post(title='Carabiners for Diwali Sale',
                content='Get 20% off on all carabiners this season. Professional grade equipment at unbeatable prices.',
                image_url='/static/images/carabiner.jpg'),
            Post(title='Ice Axes On Sale',
                content='Premium ice climbing equipment now available. Perfect for winter climbing season.',
                image_url='/static/images/ice-axe.jpg'),
        ]

        for product in products:
            db.session.add(product)
        for post in posts:
            db.session.add(post)

        if not Admin.query.first() and not app.config['SSO_ENABLED']:
            db.session.add(Admin(
                username=os.environ.get('ADMIN_USERNAME', 'admin'),
                password=generate_password_hash(os.environ.get('ADMIN_PASSWORD', 'changeme123')),
            ))

        db.session.commit()

# Routes
@app.route('/')
def index():
    featured_posts = Post.query.order_by(Post.created_at.desc()).limit(2).all()
    featured_products = Product.query.filter_by(in_stock=True).limit(3).all()
    return render_template('index.html', posts=featured_posts, products=featured_products)

@app.route('/healthz')
def healthz():
    return jsonify(status='ok', app='carved-rock-fitness', version='v1')

@app.route('/products')
def products():
    category = request.args.get('category', None)
    if category:
        products_list = Product.query.filter_by(category=category, in_stock=True).all()
    else:
        products_list = Product.query.filter_by(in_stock=True).all()

    categories = db.session.query(Product.category).distinct().all()
    categories = [cat[0] for cat in categories]
    return render_template('products.html', products=products_list, categories=categories, selected_category=category)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)

@app.route('/articles')
def articles():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('articles.html', posts=posts)

@app.route('/article/<int:post_id>')
def article_detail(post_id):
    post = Post.query.get_or_404(post_id)
    related_posts = Post.query.filter(Post.id != post_id).order_by(Post.created_at.desc()).all()
    return render_template('article_detail.html', post=post, related_posts=related_posts)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        if name and email and message:
            contact_msg = Contact(name=name, email=email, message=message)
            db.session.add(contact_msg)
            db.session.commit()
            flash('Thank you! Your message has been sent.', 'success')
            return redirect(url_for('contact'))
        flash('Please fill in all fields.', 'error')

    return render_template('contact.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if app.config['SSO_ENABLED']:
        return redirect(url_for('entra_login', next='/admin/dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        admin = Admin.query.filter_by(username=username).first()

        if admin and check_password_hash(admin.password, password):
            login_user(admin)
            return redirect(url_for('admin_dashboard'))
        flash('Invalid credentials', 'error')

    return render_template('admin_login.html')

@app.route('/auth/login')
def entra_login():
    if not app.config['SSO_ENABLED']:
        return redirect(url_for('admin_login'))

    next_url = request.args.get('next', '/admin/dashboard')
    session['post_login_redirect'] = next_url if next_url.startswith('/') else '/admin/dashboard'
    flow = get_msal_app().initiate_auth_code_flow(
        scopes=['email'],
        redirect_uri=app.config['ENTRA_REDIRECT_URI'],
    )
    session['auth_flow'] = flow
    return redirect(flow['auth_uri'])

@app.route('/auth/callback')
def entra_callback():
    if not app.config['SSO_ENABLED']:
        return redirect(url_for('index'))

    flow = session.pop('auth_flow', None)
    if not flow:
        flash('Your sign-in session expired. Please try again.', 'error')
        return redirect(url_for('entra_login'))

    result = get_msal_app().acquire_token_by_auth_code_flow(flow, request.args)
    if 'error' in result:
        app.logger.warning('Entra sign-in failed: %s', result.get('error_description'))
        flash('Microsoft sign-in failed. Please try again.', 'error')
        return redirect(url_for('index'))

    claims = result.get('id_token_claims', {})
    session['entra_user'] = {
        'name': claims.get('name') or claims.get('preferred_username') or 'Entra user',
        'username': claims.get('preferred_username') or '',
        'object_id': claims.get('oid'),
        'tenant_id': claims.get('tid'),
    }
    return redirect(session.pop('post_login_redirect', '/admin/dashboard'))

@app.route('/admin/logout')
@admin_required
def admin_logout():
    if app.config['SSO_ENABLED']:
        session.clear()
        redirect_uri = app.config.get('PUBLIC_BASE_URL') or url_for('index', _external=True)
        return redirect(
            f"https://login.microsoftonline.com/{app.config['ENTRA_TENANT_ID']}/oauth2/v2.0/logout"
            f"?post_logout_redirect_uri={redirect_uri}"
        )

    logout_user()
    return redirect(url_for('index'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    products = Product.query.all()
    posts = Post.query.all()
    contacts = Contact.query.all()
    return render_template('admin_dashboard.html', products=products, posts=posts, contacts=contacts)

@app.route('/admin/product/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        product = Product(
            name=request.form.get('name'),
            description=request.form.get('description'),
            price=float(request.form.get('price')),
            category=request.form.get('category'),
            image_url=request.form.get('image_url', 'https://placehold.co/300x300/34323f/ffffff?text=Product'),
            in_stock=request.form.get('in_stock') == 'on'
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_product.html')

@app.route('/admin/product/delete/<int:product_id>', methods=['POST'])
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/post/add', methods=['GET', 'POST'])
@admin_required
def add_post():
    if request.method == 'POST':
        post = Post(
            title=request.form.get('title'),
            content=request.form.get('content'),
            image_url=request.form.get('image_url', 'https://placehold.co/600x400/34323f/ffffff?text=Article')
        )
        db.session.add(post)
        db.session.commit()
        flash('Post added successfully', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_post.html')

@app.route('/admin/post/delete/<int:post_id>', methods=['POST'])
@admin_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted', 'success')
    return redirect(url_for('admin_dashboard'))

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    init_db(app)
    app.run(debug=False, host='0.0.0.0', port=5000)
