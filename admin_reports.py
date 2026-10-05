"""Period reports without joining payment rows into item quantities."""
import datetime as dt
import html
import sqlite3
from admin_workflow import query,pagination


def period(params):
    zone=dt.timezone(dt.timedelta(hours=5));today=dt.datetime.now(zone).date()
    start=dt.date.fromisoformat(params.get('from') or today.replace(day=1).isoformat())
    end=dt.date.fromisoformat(params.get('to') or today.isoformat())
    if end<start or (end-start).days>3660:raise ValueError('Davr noto‘g‘ri (10 yilgacha)')
    return start,end,int(dt.datetime.combine(start,dt.time(),zone).timestamp()),int(dt.datetime.combine(end+dt.timedelta(days=1),dt.time(),zone).timestamp())


def rows(db,begin,end):
    result=[]
    for v in db.execute('SELECT v.*,p.name,p.active product_active FROM product_variants v JOIN catalog_products p ON p.id=v.product_id ORDER BY p.id,v.id').fetchall():
        vid=v['id']
        # EXISTS counts each line once even if a historical order has duplicate payment rows.
        sold=db.execute("SELECT COALESCE(SUM(oi.quantity),0),COALESCE(SUM(oi.quantity*oi.unit_price),0) FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE oi.variant_id=? AND o.status!='cancelled' AND EXISTS(SELECT 1 FROM payments pay WHERE pay.order_id=o.id AND pay.status IN ('paid','refunded') AND pay.paid_at>=? AND pay.paid_at<?)",(vid,begin,end)).fetchone()
        returned=db.execute('SELECT COALESCE(SUM(r.quantity),0) FROM returns r JOIN order_items oi ON oi.id=r.order_item_id WHERE oi.variant_id=? AND r.created_at>=? AND r.created_at<?',(vid,begin,end)).fetchone()[0]
        refunded=db.execute("SELECT COALESCE(SUM(pe.amount),0) FROM payment_events pe JOIN returns r ON pe.reference='return:'||r.id JOIN order_items oi ON oi.id=r.order_item_id JOIN orders o ON o.id=oi.order_id WHERE oi.variant_id=? AND o.status!='cancelled' AND pe.new_status='refunded' AND pe.created_at>=? AND pe.created_at<?",(vid,begin,end)).fetchone()[0]
        pending=db.execute("SELECT COALESCE(SUM(oi.quantity*oi.unit_price),0),COALESCE(SUM(oi.quantity),0) FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE oi.variant_id=? AND o.status!='cancelled' AND o.created_at>=? AND o.created_at<? AND EXISTS(SELECT 1 FROM payments pay WHERE pay.order_id=o.id AND pay.status IN ('pending','cash_on_delivery')) AND NOT EXISTS(SELECT 1 FROM payments pay WHERE pay.order_id=o.id AND pay.status IN ('paid','refunded','refund_pending'))",(vid,begin,end)).fetchone()
        shipped=db.execute("SELECT COALESCE(SUM(-stock_delta),0) FROM inventory_movements WHERE variant_id=? AND reason='shipment' AND created_at>=? AND created_at<?",(vid,begin,end)).fetchone()[0]
        cancelled=db.execute("SELECT COALESCE(SUM(oi.quantity),0),COALESCE(SUM(oi.quantity*oi.unit_price),0) FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE oi.variant_id=? AND o.status='cancelled' AND o.created_at>=? AND o.created_at<?",(vid,begin,end)).fetchone()
        reserved_value=db.execute("SELECT COALESCE(SUM(oi.quantity*oi.unit_price),0) FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE oi.variant_id=? AND o.status IN ('new','confirmed','warehouse','packing')",(vid,)).fetchone()[0]
        returned_value=db.execute('SELECT COALESCE(SUM(r.quantity*oi.unit_price),0) FROM returns r JOIN order_items oi ON oi.id=r.order_item_id WHERE oi.variant_id=? AND r.created_at>=? AND r.created_at<?',(vid,begin,end)).fetchone()[0]
        result.append({**dict(v),'sold':sold[0],'gross':sold[1],'returned':returned,'refund':refunded,'net':sold[1]-refunded,'pending':pending[0],'pending_qty':pending[1],'cancelled':cancelled[0],'cancelled_value':cancelled[1],'reserved_value':reserved_value,'returned_value':returned_value,'shipped':shipped})
    product_sales={}
    for r in result:product_sales[r['product_id']]=product_sales.get(r['product_id'],0)+r['sold']
    for r in result:r['unsold']=product_sales[r['product_id']]==0
    return result


def page(h,session,user,db_path,finance):
    params=query(h);start,end,begin,until=period(params)
    with sqlite3.connect(db_path) as db:
        db.row_factory=sqlite3.Row;data=rows(db,begin,until)
        unknown=db.execute("SELECT COUNT(*) FROM payments WHERE status='paid' AND paid_at IS NULL").fetchone()[0]
    q=params.get('q','').casefold();mode=params.get('mode','')
    data=[r for r in data if (not q or q in r['name'].casefold() or q in (r['sku'] or '').casefold()) and (mode!='unsold' or r['unsold'])]
    offset,pager=pagination(params,len(data))
    content=f'<main class="container-page admin-main"><h1>Hisobotlar</h1><form class="admin-filters"><label>Boshlanish<input class="form-input" type="date" name="from" value="{start}"></label><label>Tugash<input class="form-input" type="date" name="to" value="{end}"></label><label>Nom / SKU<input class="form-input" name="q" value="{html.escape(params.get("q",""),quote=True)}"></label><label>Ko‘rsatish<select class="form-input" name="mode"><option value="">Barchasi</option><option value="unsold" {"selected" if mode=="unsold" else ""}>Davrda sotilmagan</option></select></label><button class="btn-primary">Hisoblash</button></form>'
    content+='<p>Davr: Toshkent vaqti, ikkala sana ham kiradi. Sotilgan dona — paid_at davridagi tasdiqlangan to‘lovli, bekor qilinmagan buyurtma birliklari. Qaytarilgan dona — qaytarish sanasi; tushum — davrdagi savdo minus shu davrda tasdiqlangan pul qaytarishlari. Qoldiq/rezerv — hozirgi holat. “Sotilmagan” barcha variantlari bo‘yicha davrda savdosi yo‘q mahsulot.</p>'
    content+='<p>To\u2018lanmagan va bekor qilingan birliklar buyurtma yaratilgan davr bo\u2018yicha; rezerv hozirgi buyurtmalarga tegishli. Qaytgan tovar qiymati va haqiqiy pul qaytarish alohida.</p>'
    if unknown:content+=f'<p role="status">{unknown} ta eski paid yozuvida paid_at yo‘q; davr savdosiga taxmin bilan qo‘shilmadi.</p>'
    if finance:content+=f'<div class="admin-card"><b>Tasdiqlangan sof tushum: {sum(r["net"] for r in data)//100:,} so‘m</b><p>Kutilayotgan: {sum(r["pending"] for r in data)//100:,} so‘m</p></div>'
    content+='<div class="admin-orders">'
    for r in data[offset:offset+20]:
        content+=f'<article class="admin-card"><h2>{html.escape(r["name"])}</h2><p>SKU {html.escape(r["sku"] or "LEGACY-"+str(r["id"]))} · variant #{r["id"]}</p><dl><dt>Sotilgan</dt><dd>{r["sold"]}</dd><dt>Qoldiq</dt><dd>{r["stock"]}</dd><dt>Rezerv</dt><dd>{r["reserved"]}</dd><dt>Mavjud</dt><dd>{r["stock"]-r["reserved"]}</dd><dt>Jo&#8216;natilgan</dt><dd>{r["shipped"]}</dd><dt>Qaytgan</dt><dd>{r["returned"]}</dd></dl>'
        content+=f'<p>To‘lanmagan: {r["pending_qty"]} dona; bekor qilingan: {r["cancelled"]} dona.</p>'
        if finance:content+=f'<p>Bekor buyurtmalar: {r["cancelled_value"]//100:,} so‘m; buyurtma rezervi: {r["reserved_value"]//100:,} so‘m; qaytgan tovar qiymati: {r["returned_value"]//100:,} so‘m. Bu summalar tushum emas.</p>'
        if finance:content+=f'<p>Sof tushum: {r["net"]//100:,} so‘m; kutilayotgan: {r["pending"]//100:,} so‘m</p>'
        content+='</article>'
    if not data:content+='<p class="admin-empty">Tanlangan davr/filtrda yozuv yo‘q.</p>'
    return h.send_html(h.admin_shell('Hisobotlar',content+'</div>'+pager+'</main>',user,session),session)
