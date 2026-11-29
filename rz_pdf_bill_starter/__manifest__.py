{
    'name': 'PDF Bill Starter: Vendor Bill from Supplier PDF, Supplier Detected Automatically (Free)',
    'version': '18.0.1.0.0',
    'summary': 'Free: drop a supplier invoice PDF on a draft vendor bill, the supplier is found from the PDF text '
               '(name, VAT, e-mail) and the PDF is attached and shown next to the bill. Local, no credits, no AI.',
    'author': 'RazTech',
    'support': 'tianay.razakamanana.mu@gmail.com',
    'category': 'Accounting/Accounting',
    'depends': ['account'],
    'external_dependencies': {'python': ['pdfplumber']},
    'data': [
        'security/ir.model.access.csv',
        'wizard/pdf_bill_wizard_views.xml',
        'views/account_move_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
