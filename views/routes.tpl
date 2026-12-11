% rebase('_base.tpl', title=t('routes'))
% include('_lang', back='routes')
  <h1>{{t('routes')}}, IP  {{ip}}</h1>

<div>
    % for i in routes:
  <div class="routes-li"><span>{{i['method']}}</span>
    <a href={{i['path']}}>{{i['path']}}</a></div>
    % end
</div>
