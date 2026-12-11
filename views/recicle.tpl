% rebase('_base.tpl', title='Recicle')
<header>
  <div class="top-bar">
  % include('_lang', back='recicle')
  <form method="post" action="/logout">
    <span class="who">{{user['name']}}</span>
    <a id='settings' class="btn"  href="/settings">{{t('settings')}}</a>
    <button class="logout btn">{{t('logout')}}</button>
  </form>
  </div>
  
  <h1 class="sr-only">{{t('events')}}</h1>
</header>

    <div id="content" data-save-failed="{{t('save_failed')}}">
    % include('_content', events=events, days=days)
  </div>
  <a href="#buttons" id="jump" class="jump" aria-label="{{t('jump')}}">↓</a>