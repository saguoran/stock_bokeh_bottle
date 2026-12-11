% last = days[-1]['rows'][-1]['event'] if days else None

% if days:
  % for d in days:
<h3>{{fdate(d['date'])}}</h3>
<ul>
    % for r in d['rows']:
  <li class="event-li"><time>{{ftime(r['time'])}}</time> {{label(r['event'])}}</li>
    % end
</ul>
  % end
% else:
<p class="empty">{{t('empty')}}</p>
% end

<form method="post" id="buttons">
  % for e in events:
  <button class="btn {{'latest' if e['name'] == last else ''}} l-height" data-id="{{e['id']}}" name="event_id" value="{{e['id']}}">{{label(e['name'])}}</button>
  % end
</form>