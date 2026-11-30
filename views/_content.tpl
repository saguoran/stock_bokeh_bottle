% latest = pins[0]['event'] if pins else None

<form method="post">
  % for e in events:
  <button class="{{'latest' if e['name'] == latest else ''}}" name="event_id" value="{{e['id']}}">{{label(e['name'])}}</button>
  % end
</form>

<h2>{{t('recent')}}</h2>
<table>
  <tr><th>{{t('col_event')}}</th><th>{{t('col_time')}}</th></tr>
  % for p in pins:
  <tr><td>{{label(p['event'])}}</td><td>{{p['recorded_at']}}</td></tr>
  % end
</table>