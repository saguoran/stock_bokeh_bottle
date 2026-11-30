<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Log in</title>
  <link rel="stylesheet" href="/static/style.css">
</head>
<body>
  <h1>Log in</h1>

  % if error:
  <p class="error">{{error}}</p>
  % end

  <form method="post" class="login">
    <input type="email" name="email" placeholder="Email" value="{{email}}"
           autocomplete="username" required autofocus>
    <input type="password" name="password" placeholder="Password"
           autocomplete="current-password" required>
    <button>Log in</button>
  </form>
</body>
</html>