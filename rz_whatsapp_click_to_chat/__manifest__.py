{
    'name': 'WhatsApp Click to Chat',
    'version': '18.0.1.1.0',
    'summary': 'A WhatsApp button on quotations, sales orders, invoices and contacts. It opens WhatsApp, on the phone or on the web, with a ready message and the link to the document. No API and no Meta account.',
    'author': 'RazTech',
    'support': 'tianay.razakamanana.mu@gmail.com',
    'category': 'Sales/Sales',
    'depends': ['sale_management', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/click_to_chat_wizard_views.xml',
        'views/document_views.xml',
    ],
    'assets': {'web.assets_backend': ['rz_whatsapp_click_to_chat/static/src/rz.css']},
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
