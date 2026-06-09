from app import login_mgr
from app.models import User

@login_mgr.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
