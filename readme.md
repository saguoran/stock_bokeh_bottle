``` fish
gunicorn app:application \
  --bind 127.0.0.1:8000 \
  --bind 192.168.1.176:8000 \
  --reload \
  --log-level debug \
  --access-logfile - \
  --error-logfile -
``` 
zip -r archive app.py z_auth.py z_database.py z_db_add_user.py z_i18n.py z_recicle.py z_user_routes.py views static


# Iphona Safari devtool
<script src="https://cdn.jsdelivr.net/npm/eruda"></script>
<script>eruda.init();</script>