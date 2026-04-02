import os
import sys

from django.core.management import execute_from_command_line


def build_argv():
    argv = sys.argv[:]
    if len(argv) > 1:
        return argv

    host = os.getenv('SF_BACKEND_HOST', '0.0.0.0')
    port = os.getenv('SF_BACKEND_PORT', '8000')
    return [argv[0], 'runserver', f'{host}:{port}']


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

    base_dir = os.path.dirname(os.path.abspath(__file__))
    argv = build_argv()

    if len(sys.argv) == 1:
        print(f'🚀 Starting Django Server on http://{argv[2]} ...')
    else:
        print(f'🚀 Running Django command: {" ".join(argv[1:])}')
    print(f'📂 Project Root: {base_dir}')

    try:
        execute_from_command_line(argv)
    except KeyboardInterrupt:
        print('\n🛑 Server stopped by user.')


if __name__ == '__main__':
    main()
