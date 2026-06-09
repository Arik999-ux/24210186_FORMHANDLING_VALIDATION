from app import create_app, db
from app.models import User, Mahasiswa, Jurusan, Biodata, Hobi, Pendaftaran
from app.utils.user_loader import load_user  # noqa: F401

app = create_app("development")

@app.shell_context_processor
def make_shell_context():
    return dict(db=db, User=User, Mahasiswa=Mahasiswa,
                Jurusan=Jurusan, Biodata=Biodata,
                Hobi=Hobi, Pendaftaran=Pendaftaran)

if __name__ == "__main__":
    app.run(debug=True)
