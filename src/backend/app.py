import os
import sys
import subprocess

def main():
    """
    一键启动 Django 后端服务
    """
    # 设置 Django 环境变量
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
    
    # 获取当前脚本所在目录
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    print("🚀 Starting Django Server on http://127.0.0.1:8000 ...")
    print(f"📂 Project Root: {base_dir}")
    
    try:
        # 调用 manage.py runserver
        # 使用 sys.executable 确保使用当前 Python 解释器
        subprocess.run([sys.executable, os.path.join(base_dir, 'manage.py'), 'runserver', '0.0.0.0:8000'])
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user.")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == '__main__':
    main()
