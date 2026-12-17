% rebase('_base.tpl', title=t('settings'))
<header>
  <div class="top-bar">
  % include('_lang', back='settings')
  <form method="post" action="/logout">
    <span class="who">{{user['name']}}</span>
    <a  class="btn"  href="/recicle">{{t('events')}}</a>
    <button class="logout btn">{{t('logout')}}</button>
  </form>
  </div>
  
  <h1 class="sr-only">{{t('settings')}}</h1>
</header>

<div class="flex-end">
    <a  class="btn l-padding"  href="/settings">{{t('reset')}}</a>
  <form method="post" id="save_events" action="/save_events">
    <button id="save_events_btn" class="btn l-padding">{{t('save_events')}}</button>
  </form>
  </div>
  <section>
<h1>{{t('tutorial')}}</h1>
<ol>
<li>{{t('tutorial_li1')}}</li>
<li>{{t('tutorial_li2')}}</li>
</ol>
</section>
<div id="sort_events" class="sort_events">
% for index,event in enumerate(events):
    <div  {{'disabled' if event['id'] not in user_events else ''}}  class="event_square" data-position="{{index}}" data-id="{{event['id']}}" data-name="{{event['name']}}">{{label(event['name'])}}</div>
% end
</div>

<!-- jsDelivr :: Sortable :: Latest (https://www.jsdelivr.com/package/npm/sortablejs) -->
<script src="https://cdn.jsdelivr.net/npm/sortablejs@latest/Sortable.min.js"></script>

<script>
const list = document.getElementById('sort_events');
new Sortable(sort_events, {
    animation: 150,
    group:'sort_events',
    ghostClass: 'blue-background-class',
});
document.addEventListener("click",(event)=>{
   if (event.target.matches('.event_square')) {
    //console.log(event.target);
        if(event.target.getAttribute("disabled")===""){
            event.target.removeAttribute("disabled");
            list.prepend(event.target);
        }else{
            event.target.setAttribute("disabled", "")
            list.appendChild(event.target);
        }
        return;
    }
});
const form = document.querySelector("#save_events");
form.addEventListener("submit", async (ev) => {
    const overlay = document.getElementById("overlay");
  overlay.removeAttribute("disabled");
    
  const body = Array.from(document.querySelectorAll('[data-id]:not([disabled])')).map(node => node.dataset.id);
  //console.log(body); 
  //debugger;

   const input = document.createElement('input');
    input.type = 'hidden';
    input.name = 'events';
    input.value = JSON.stringify(body);
    input.className = 'event-input';
    form.appendChild(input);

    overlay.setAttribute("disabled", "");
});
</script>