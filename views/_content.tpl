
% latest = pins[0]['event'] if pins else None

<form method="post">
  % for e in events:
  <button class="{{'latest' if e['name'] == latest else ''}}" name="event_id" value="{{e['id']}}">{{e['name']}}</button>
  % end
</form>

<h2>Recent pins</h2>
<table border="1" cellpadding="4">
  <tr><th>Event</th><th>Time (CST)</th></tr>
  % for p in pins:
  <tr><td>{{p['event']}}</td><td>{{p['recorded_at']}}</td></tr>
  % end
</table>