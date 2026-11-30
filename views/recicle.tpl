<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Recicle</title>
  <link rel="stylesheet" href="/static/recicle.css">
</head>
<body>
  <header class="bar">
  <h1>Events</h1>
  <form method="post" action="/logout">
    <span>{{user['name']}}</span>
    <button class="logout">Log out</button>
  </form>
</header>

  <div id="content">
    % include('_content', events=events, pins=pins)
  </div>

  <script src="/static/app.js" defer></script>
</body>
</html>