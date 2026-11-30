<nav class="lang">
  % for code, name in lang_names:
  % if code == lang:
  <strong>{{name}}</strong>
  % else:
  <a href="/lang/{{code}}?next={{back}}">{{name}}</a>
  % end
  % end
</nav>