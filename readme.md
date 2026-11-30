``` fish
gunicorn app:application \
  --bind 127.0.0.1:8000 \
  --bind 192.168.1.176:8000 \
  --reload \
  --log-level debug \
  --access-logfile - \
  --error-logfile -
```