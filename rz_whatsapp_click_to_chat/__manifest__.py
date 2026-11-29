{
    'name': 'WhatsApp Click to Chat: Send Quotations, Invoices & Contacts via WhatsApp (Free)',
    'version': '18.0.1.0.0',
    'summary': 'Free WhatsApp button on quotations, sales orders, invoices and contacts: opens WhatsApp (phone or '
               'WhatsApp Web) with a ready message and the document link. No API, no Meta account, no setup.',
    'author': 'RazTech',
    'support': 'tianay.razakamanana.mu@gmail.com',
    'category': 'Sales/Sales',
    'depends': ['sale_management', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/click_to_chat_wizard_views.xml',
        'views/document_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
