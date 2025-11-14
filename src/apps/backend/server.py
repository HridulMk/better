from dotenv import load_dotenv
from flask import Flask, jsonify
from flask.typing import ResponseReturnValue
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

# Blueprints
from bin.blueprints import api_blueprint, img_assets_blueprint, react_blueprint

# REST API servers (existing modules)
from modules.account.rest_api.account_rest_api_server import AccountRestApiServer
from modules.authentication.rest_api.authentication_rest_api_server import AuthenticationRestApiServer
from modules.task.rest_api.task_rest_api_server import TaskRestApiServer

# COMMENT API SERVER (new)
from modules.comment.rest_api.comment_rest_api_server import CommentRestApiServer

# Application services
from modules.application.application_service import ApplicationService
from modules.application.errors import AppError, WorkerClientConnectionError
from modules.application.workers.health_check_worker import HealthCheckWorker

# Config & Logging
from modules.config.config_service import ConfigService
from modules.logger.logger_manager import LoggerManager
from modules.logger.logger import Logger

# Bootstrap
from scripts.bootstrap_app import BootstrapApp


# -------------------------------------------------------
# INITIAL SETUP
# -------------------------------------------------------
load_dotenv()

app = Flask(__name__)
cors = CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})

# Initialize Logger System
LoggerManager.mount_logger()

# Run startup tasks
BootstrapApp().run()

# Connect to Temporal Server
try:
    ApplicationService.connect_temporal_server()

    # Start periodic health check worker
    ApplicationService.schedule_worker_as_cron(
        cls=HealthCheckWorker,
        cron_schedule="*/10 * * * *"
    )

except WorkerClientConnectionError as e:
    Logger.critical(message=e.message)


# -------------------------------------------------------
# PROXY FIX (If needed)
# -------------------------------------------------------
if ConfigService.has_value("is_server_running_behind_proxy") and ConfigService[bool].get_value(
    "is_server_running_behind_proxy"
):
    app.wsgi_app = ProxyFix(app.wsgi_app)  # type: ignore


# -------------------------------------------------------
# REGISTER ALL REST APIs
# -------------------------------------------------------

# Authentication APIs
authentication_blueprint = AuthenticationRestApiServer.create()
api_blueprint.register_blueprint(authentication_blueprint)

# Account APIs
account_blueprint = AccountRestApiServer.create()
api_blueprint.register_blueprint(account_blueprint)

# Task APIs
task_blueprint = TaskRestApiServer.create()
api_blueprint.register_blueprint(task_blueprint)

# Comment APIs  (YOUR NEW MODULE)
comment_blueprint = CommentRestApiServer.create()
api_blueprint.register_blueprint(comment_blueprint)

# Register main API blueprint
app.register_blueprint(api_blueprint)

# -------------------------------------------------------
# FRONTEND BLUEPRINTS
# -------------------------------------------------------
app.register_blueprint(img_assets_blueprint)
app.register_blueprint(react_blueprint)


# -------------------------------------------------------
# GLOBAL ERROR HANDLERS
# -------------------------------------------------------
@app.errorhandler(AppError)
def handle_error(exc: AppError) -> ResponseReturnValue:
    return jsonify({"message": exc.message, "code": exc.code}), exc.http_code or 500
