from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ProductBarcodeAlias(models.Model):
    _name = 'product.barcode.alias'
    _description = 'Product Barcode Alias'

    name = fields.Char(string='Barcode', required=True)
    product_id = fields.Many2one('product.template', string='Product', ondelete='cascade', required=True)
    linked_user_id = fields.Many2one('res.users', string='Linked User', default=lambda self: self.env.user)
    date_linked = fields.Datetime(string='Date Linked', default=fields.Datetime.now)
    session_info = fields.Char(string='Session Info')

    _sql_constraints = [
        ('name_uniq', 'unique (name)', 'The barcode must be unique!'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name'):
                vals['name'] = vals['name'].strip()
        return super(ProductBarcodeAlias, self).create(vals_list)

    def write(self, vals):
        if vals.get('name'):
            vals['name'] = vals['name'].strip()
        return super(ProductBarcodeAlias, self).write(vals)

    @api.constrains('name')
    def _check_name_uniqueness(self):
        for record in self:
            if record.name:
                barcode = record.name.strip()
                # Check if it exists as an alias elsewhere
                if self.search_count([('name', '=', barcode), ('id', '!=', record.id)]) > 0:
                    raise ValidationError(_('The barcode %s is already used as an alias.') % barcode)
                
                # Check if it exists as a main barcode in any product
                duplicate = self.env['product.product'].search([('barcode', '=', barcode)], limit=1)
                if duplicate:
                    raise ValidationError(_('The barcode %s is already used as a main barcode for product %s.') % (barcode, duplicate.display_name))
