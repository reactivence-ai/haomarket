/* Schema controls only; product values are entered by the operator. */
document.querySelectorAll('form').forEach(form => {
  const preset = form.querySelector('[data-attribute-preset]');
  const kind = form.elements.namedItem('kind');
  const choices = form.querySelector('[data-attribute-choices]');
  const update = () => { if (choices) choices.hidden = kind.value !== 'choice'; };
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
