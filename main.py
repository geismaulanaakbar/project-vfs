from backend.vfs import VirtualFileSystem
from frontend.app import ExplorerApp

if __name__ == "__main__":
    app = ExplorerApp(VirtualFileSystem())
    app.mainloop()
