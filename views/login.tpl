<!doctype html>
<html lang="{{'zh-CN' if lang == 'zh' else lang}}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{{t('login')}}</title>
  <link rel="stylesheet" href="/static/recicle.css">
</head>
<body>
% include('_lang', back='login')
  <h1>{{t('login')}}</h1>

  % if notice:
  <p class="notice">{{notice}}</p>
  % end

  % if error:
  <p class="error">{{error}}</p>
  % end

  <form method="post" class="login">
    <input type="email" name="email" placeholder="{{t('email')}}" value="{{email}}"
           autocomplete="username" required autofocus>
    <input type="password" name="password" placeholder="{{t('password')}}"
           autocomplete="current-password" required>
    <button>{{t('login')}}</button>
  </form>
</body>
</html>