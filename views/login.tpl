% rebase('_base.tpl', title=t('login'))
% include('_lang', back='login')
  <h1>{{t('login')}}</h1>

  % if notice:
  <p class="notice">{{notice}}</p>
  % end

  % if error:
  <p class="error">{{error}}</p>
  % end

  <form method="post" class="login">
    <input type="username" name="username" placeholder="{{t('username')}}" value="{{username}}"
           autocomplete="username" required autofocus>
    <input type="password" name="password" placeholder="{{t('password')}}"
           autocomplete="current-password" required>
    <button>{{t('login')}}</button>
  </form>

