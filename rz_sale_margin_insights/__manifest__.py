{
    'name': 'Sale Order Margin Report',
    'version': '20.0.1.3.0',
    'summary': 'Sales margin of every quotation and sales order: a margin % column, red below your target, the lowest price you can offer on each line, a notice on low-margin quotations and a margin analysis by salesperson, customer and product.',
    'author': 'RazTech',
    'support': 'tianay.razakamanana.mu@gmail.com',
    'category': 'Sales/Sales',
    'depends': ['sale_management', 'sale_margin'],
    'data': [
        'views/res_config_settings_views.xml',
        'views/sale_order_views.xml',
        'views/margin_analysis_views.xml',
    ],
    'assets': {'web.assets_backend': ['rz_sale_margin_insights/static/src/rz.css']},
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
