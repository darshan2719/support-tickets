SECRET_KEY = 'aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789abcdefghij'

GUEST_TOKEN_JWT_SECRET = 'aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789abcdefghij'
GUEST_TOKEN_JWT_ALGO = 'HS256'
GUEST_TOKEN_JWT_EXP_SECONDS = 300

TALISMAN_ENABLED = False
WTF_CSRF_ENABLED = False

SESSION_COOKIE_SAMESITE = None
SESSION_COOKIE_SECURE = False
SESSION_COOKIE_HTTPONLY = False

PUBLIC_ROLE_LIKE = 'Gamma'

ENABLE_CORS = True
CORS_OPTIONS = {
    'supports_credentials': True,
    'allow_headers': ['*'],
    'resources': ['*'],
    'origins': ['http://localhost:5173', 'http://localhost:8000']
}

HTTP_HEADERS = {}

FEATURE_FLAGS = {
    'EMBEDDED_SUPERSET': True,
    'EMBEDDABLE_CHARTS': True,
    'ENABLE_TEMPLATE_PROCESSING': True,
}