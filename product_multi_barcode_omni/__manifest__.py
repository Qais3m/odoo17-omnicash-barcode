{
    'name': 'Product Multi-Barcode Omni',
    'version': '17.0.1.1.0',
    'category': 'Sales/Sales',
    'summary': 'Allows multiple barcodes per product, compatible with mobile POS.',
    'description': """
        This module allows products to have multiple barcodes by adding a barcode alias model.
        It also extends the product search to include these aliases, including in POS.
    """,
    'author': 'Qais Mashah',
    'depends': ['product', 'point_of_sale'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_template_views.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'product_multi_barcode_omni/static/src/app/store/db.js',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'OPL-1',
    'price': 25.00,
    'currency': 'EUR',
    'images': ['static/description/banner.png'],
}