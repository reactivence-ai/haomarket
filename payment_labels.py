"""Display-only payment names; accounting states remain unchanged."""
STATUS = {
    'pending': 'To‘lov kutilmoqda',
    'cash_on_delivery': 'Naqd to‘lov kutilmoqda',
    'paid': 'To‘langan',
    'cancelled': 'Bekor qilingan',
    'failed': 'To‘lov amalga oshmadi',
    'refund_pending': 'Pulni qaytarish kutilmoqda',
    'refunded': 'Pul qaytarilgan',
}
PROVIDER = {'cash': 'Naqd pul', 'click': 'Click'}


def status_label(value):
    return STATUS.get(value, 'To‘lov holatini tekshirish kerak')


def provider_label(value):
    return PROVIDER.get(value, 'Boshqa to‘lov usuli')
