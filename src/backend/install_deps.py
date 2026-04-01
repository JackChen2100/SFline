import subprocess
import sys

def install():
    print("🚀 Installing Backend Dependencies...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "django-simpleui"])
    print("✅ Done.")

if __name__ == "__main__":
    install()
