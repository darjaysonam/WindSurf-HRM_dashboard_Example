import os
from backend.app import create_app
from backend.config import DevelopmentConfig, ProductionConfig

# Choose config based on environment variable (default development)
config_name = os.getenv('FLASK_CONFIG', 'development')
ConfigClass = ProductionConfig if config_name == 'production' else DevelopmentConfig

app = create_app(config_name=config_name)

if __name__ == '__main__':
    # Port can be overridden via HRM_PORT env var; default 5001 to avoid conflict
    port = int(os.getenv('HRM_PORT', '5001'))
    app.run(host='0.0.0.0', port=port, debug=False)
