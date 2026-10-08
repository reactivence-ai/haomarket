/* Schema controls only; product values are entered by the operator. */
document.querySelectorAll('form').forEach(form => {
  const preset = form.querySelector('[data-attribute-preset]');
  const kind = form.elements.namedItem('kind');
  const choices = form.querySelector('[data-attribute-choices]');
  const update = () => { if (choices) choices.hidden = !['choice','multichoice'].includes(kind.value); };
  kind?.addEventListener('change', update);
  preset?.addEventListener('change', () => {
    const option = preset.selectedOptions[0];
    if (!option.value) return;
    form.elements.namedItem('label').value = option.value;
    form.elements.namedItem('key').value = '';
    kind.value = option.dataset.kind;
    form.elements.namedItem('scope').value = option.dataset.scope;
    update();
  });
  update();
});

const editor=document.querySelector('[data-product-editor]');
if(editor){
  let timer,busy=false,queued=null,dirty=false;
  const status=editor.querySelector('[data-save-status]');
  async function save(intent='draft',automatic=false){
    if(busy){if(!queued || !automatic)queued={intent,automatic};return false;}busy=true;
    const creating=!editor.action.match(/\/\d+$/);
    editor.querySelectorAll('[data-error-for],[data-form-errors]').forEach(e=>e.textContent='');
    const data=new FormData(editor);data.set('intent',intent);if(automatic)data.set('autosave','1');
    status.textContent='Saqlanmoqda…';
    try{
      const r=await fetch(editor.action,{method:'POST',body:new URLSearchParams(data),headers:{Accept:'application/json'}});
      const result=await r.json();
      if(!r.ok){for(const [field,message] of Object.entries(result.errors||{_form:'Saqlanmadi. Sahifani yangilang.'})){
        const target=[...editor.querySelectorAll('[data-error-for]')].find(e=>e.dataset.errorFor===field)||editor.querySelector('[data-form-errors]');target.textContent=message;
      }status.textContent='Saqlanmadi — kiritilgan qiymatlar formada qoldi.';return false;}
      editor.action='/admin/products/'+result.id;editor.elements.revision.value=result.revision;
      status.textContent=result.published?'Saytga chiqarildi.':'Qoralama serverda saqlandi.';
      history.replaceState(null,'',result.url);
      document.querySelector('[data-category-select] [name=edit]').value=result.id;
      dirty=false;
      if(creating || intent==='preview' || intent==='publish'){
        const page=await (await fetch(result.url)).text();const doc=new DOMParser().parseFromString(page,'text/html');
        document.querySelector('.editor-extras').replaceChildren(...doc.querySelector('.editor-extras').childNodes);
      }
      if(intent==='preview'||intent==='publish')document.querySelector('#review')?.scrollIntoView({behavior:'smooth'});
      if(result.published)editor.dataset.draft='0';
      return true;
    }catch(e){status.textContent='Aloqa uzildi. Qiymatlar shu oynada qoldi; qayta saqlang.';return false;}
    finally{busy=false;if(queued){const next=queued;queued=null;await save(next.intent,next.automatic);}}
  }
  editor.addEventListener('submit',e=>{e.preventDefault();clearTimeout(timer);save(e.submitter?.value||'draft');});
  editor.addEventListener('input',()=>{dirty=true;if(editor.dataset.draft==='1'){clearTimeout(timer);timer=setTimeout(()=>save('draft',true),1600);}});
  document.querySelector('[data-category-select]')?.addEventListener('submit',async e=>{
    if(!dirty&&!busy)return;
    e.preventDefault();clearTimeout(timer);
    if(await save(editor.dataset.draft==='1'?'draft':'preview'))e.target.submit();
  });
  document.addEventListener('submit',async e=>{
    if(!e.target.closest('.editor-extras')||e.target.dataset.resumeSubmit==='1'||(!dirty&&!busy))return;
    e.preventDefault();clearTimeout(timer);const button=e.submitter;
    // Saving active basics must not replace the pending file/variant form.
    if(await save(editor.dataset.draft==='1'?'draft':'save')){
      e.target.dataset.resumeSubmit='1';e.target.requestSubmit(button);
    }
  });
}
document.querySelector('[data-category-select] select')?.addEventListener('change',e=>e.target.form.requestSubmit());
