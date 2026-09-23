(() => {
  const toast = (message, failed = false) => {
    const box = document.querySelector("[data-cart-toast]");
    const label = box?.querySelector("[data-cart-toast-message]");
    if (!box || !label) return;
    label.textContent = message;
    box.classList.toggle("bg-red-700", failed);
    box.classList.toggle("bg-stone-950", !failed);
    box.classList.remove("translate-y-5", "opacity-0");
    box.classList.add("translate-y-0", "opacity-100");
  };
  const updateTokens = (token) => {
    document.querySelectorAll('input[name="_token"]').forEach((input) => { input.value = token; });
    document.querySelector('meta[name="csrf-token"]')?.setAttribute("content", token);
  };
  const submitCart = async (form, retried = false) => {
    const response = await fetch(form.action, {method: "POST", body: new FormData(form), headers: {Accept: "application/json"}, credentials: "same-origin"});
    const data = await response.json().catch(() => ({}));
    if (response.status === 403 && data.code === "csrf_expired" && data.csrf && !retried) {
      const refresh = await fetch("/sessiya-tokeni", {headers: {Accept: "application/json"}, credentials: "same-origin", cache: "no-store"});
      const fresh = await refresh.json().catch(() => ({}));
      updateTokens(fresh.csrf || data.csrf);
      return submitCart(form, true);
    }
    if (!response.ok) throw new Error(data.message || "Mahsulotni savatga qo‘shib bo‘lmadi.");
    return data;
  };
  document.addEventListener("submit", async (event) => {
    const form = event.target.closest?.("[data-cart-add-form]");
    if (!form || event.submitter?.matches("[data-buy-now]")) return;
    event.preventDefault(); event.stopImmediatePropagation();
    if (!form.reportValidity()) return;
    const button = form.querySelector("[data-cart-add-submit]");
    const label = button?.querySelector("[data-button-label]");
    button?.setAttribute("disabled", "disabled");
    if (label) label.textContent = "Qo‘shilmoqda…";
    try {
      const data = await submitCart(form);
      const count = document.querySelector("[data-cart-count]");
      if (count) { count.textContent = data.cart_count; count.classList.remove("hidden"); count.classList.add("inline-grid"); }
      toast(data.message || "Mahsulot savatga qo‘shildi.");
    } catch (error) { toast(error.message || "Mahsulotni savatga qo‘shib bo‘lmadi.", true); }
    finally { button?.removeAttribute("disabled"); if (label) label.textContent = "Savatga qo‘shish"; }
  }, true);
})();
