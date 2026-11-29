{
    'name': 'Sale Margin Insights: Margin % on Quotations, Low-Margin Alert & Margin Analysis (Free)',
    'version': '19.0.1.0.0',
    'summary': 'Free: margin % column on quotations and sales orders, red when below your target margin, a low-margin '
               'banner on the order, and a margin analysis by salesperson, customer and product.',
    'author': 'RazTech',
    'support': 'tianay.razakamanana.mu@gmail.com',
    'category': 'Sales/Sales',
    'depends': ['sale_management', 'sale_margin'],
    'data': [
        'views/res_config_settings_views.xml',
        'views/sale_order_views.xml',
        'views/margin_analysis_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
