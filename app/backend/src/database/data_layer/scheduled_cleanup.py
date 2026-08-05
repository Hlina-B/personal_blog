"""
    - get user
    - filter all the deleted users by checking is_delete == false
    - for those deleted user one at a time, scan all category and remove articles 
    (since each article deletes any associated comments, we don't have to scan there)
"""
from apscheduler.schedulers.background import BackgroundScheduler

from models.schemas import Persistance, User, Article
import database.data_layer.rw as db
import services.article_service as article

scheduler = BackgroundScheduler()

def db_clean_up():
    users = db.load(Persistance.USER, Persistance.USER_FILE, User)
    acls = article.get_articles()
    articles = {k: art for v in acls.values() for k, art in v.items()}
    deleted_users = [user for user in users.values() if user.is_deleted]
    for user in deleted_users:
        articles_to_be_deleted = [art for art in articles.values() if art.user_id == user.id]
        for art_tbd in articles_to_be_deleted:
            article.del_article(art_tbd.id, user.id, art_tbd.category_id) # This delete associated comment as well
        users.pop(user.id, None)
    db.save(Persistance.USER, Persistance.USER_FILE, users)

@scheduler.scheduled_job('cron', hour=3, minute=0)
def scheduled_cleanup():
    print("Starting 3:00 AM database cleanup...")
    db_clean_up()

scheduler.start()