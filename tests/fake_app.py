import fastapi
import httpx
from fastapi.middleware.cors import CORSMiddleware

SECRET_SIGNATURE = 'signature-that-must-not-leak'
SECRET_LOCAL = 'local-value-that-must-not-leak'


def create_app() -> fastapi.FastAPI:
    app = fastapi.FastAPI()
    # like dsw-plugin-service-template: its send wrapper carries all request headers
    app.add_middleware(CORSMiddleware, allow_origins=['https://wizard.example.org'])

    @app.get('/projects/{project_uuid}/fail')
    def fail(project_uuid: str):
        raise RuntimeError(f'Failed for {project_uuid}')

    @app.get('/ok')
    def ok():
        return {'ok': True}

    @app.get('/download')
    def download():
        transport = httpx.MockTransport(lambda request: httpx.Response(200))
        with httpx.Client(transport=transport) as client:
            client.get(f'https://files.example.org/file.pdf?signature={SECRET_SIGNATURE}')
        return {'ok': True}

    @app.get('/local')
    def local():
        value = SECRET_LOCAL
        raise RuntimeError(f'Failed with {len(value)} characters')

    return app
