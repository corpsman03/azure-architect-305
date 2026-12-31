import pytest
import app as app_module
from app import app, db
from models import Product, Post, Admin

def test_index_route(client):
    """Test homepage loads successfully."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Carved Rock' in response.data

def test_healthz_route(client):
    response = client.get('/healthz')
    assert response.status_code == 200
    assert response.get_json() == {'app': 'carved-rock-fitness', 'status': 'ok', 'version': 'v1'}

def test_products_route(client, init_db_with_data):
    """Test products page loads."""
    response = client.get('/products')
    assert response.status_code == 200

def test_articles_route(client, init_db_with_data):
    """Test articles page loads."""
    response = client.get('/articles')
    assert response.status_code == 200

def test_about_route(client):
    """Test about page loads."""
    response = client.get('/about')
    assert response.status_code == 200

def test_contact_get(client):
    """Test contact form loads."""
    response = client.get('/contact')
    assert response.status_code == 200

def test_contact_post(client):
    """Test contact form submission."""
    response = client.post('/contact', data={
        'name': 'Test User',
        'email': 'test@example.com',
        'message': 'Test message'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Thank you' in response.data

def test_admin_login_get(client):
    """Test admin login page loads."""
    response = client.get('/admin/login')
    assert response.status_code == 200

def test_404_error(client):
    """Test 404 error page."""
    response = client.get('/nonexistent-page')
    assert response.status_code == 404

def test_product_detail(client, init_db_with_data):
    """Test product detail page."""
    response = client.get('/product/1')
    assert response.status_code == 200

def test_article_detail(client, init_db_with_data):
    """Test article detail page."""
    response = client.get('/article/1')
    assert response.status_code == 200

def test_sso_protects_admin_routes(client, monkeypatch):
    monkeypatch.setitem(app.config, 'SSO_ENABLED', True)

    response = client.get('/admin/dashboard')

    assert response.status_code == 302
    assert response.headers['Location'].endswith('/auth/login?next=/admin/dashboard')

def test_sso_login_uses_non_reserved_msal_scope(client, monkeypatch):
    class FakeMsal:
        def initiate_auth_code_flow(self, **kwargs):
            assert kwargs['scopes'] == ['email']
            assert 'prompt' not in kwargs
            return {'auth_uri': 'https://login.example.test/authorize', 'state': 'state'}

    monkeypatch.setitem(app.config, 'SSO_ENABLED', True)
    monkeypatch.setitem(
        app.config,
        'ENTRA_REDIRECT_URI',
        'https://example.test/auth/callback',
    )
    monkeypatch.setattr(app_module, 'get_msal_app', lambda: FakeMsal())

    response = client.get('/auth/login')

    assert response.status_code == 302
    assert response.headers['Location'] == 'https://login.example.test/authorize'


def test_session_secret_prefers_explicit_environment_value(monkeypatch):
    def fail_key_vault_read(*args):
        raise AssertionError('Key Vault should not be read when SECRET_KEY is set')

    monkeypatch.setattr(app_module, 'read_key_vault_secret', fail_key_vault_read)

    assert app_module.resolve_session_secret(
        'explicit-session-secret',
        'vault-name',
        'flask-session-secret',
    ) == 'explicit-session-secret'


def test_session_secret_uses_key_vault_when_configured(monkeypatch):
    monkeypatch.setattr(
        app_module,
        'read_key_vault_secret',
        lambda vault_name, secret_name: f'{vault_name}:{secret_name}',
    )

    assert app_module.resolve_session_secret(
        None,
        'vault-name',
        'flask-session-secret',
    ) == 'vault-name:flask-session-secret'
