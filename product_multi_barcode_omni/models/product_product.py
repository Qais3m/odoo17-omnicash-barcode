from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ProductProduct(models.Model):
    _inherit = 'product.product'

    barcode_alias_search_string = fields.Char(related='product_tmpl_id.barcode_alias_search_string', readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('barcode'):
                vals['barcode'] = vals['barcode'].strip()
        return super(ProductProduct, self).create(vals_list)

    def write(self, vals):
        if vals.get('barcode'):
            vals['barcode'] = vals['barcode'].strip()
        return super(ProductProduct, self).write(vals)

    @api.constrains('barcode')
    def _check_barcode_uniqueness(self):
        for record in self:
            if not record.barcode:
                continue
            barcode = record.barcode.strip()
            # Check other products
            if self.search_count([('barcode', '=', barcode), ('id', '!=', record.id)]) > 0:
                raise ValidationError(_('The barcode %s is already used as a main barcode on another product.') % barcode)
            
            # Check aliases
            alias = self.env['product.barcode.alias'].search([('name', '=', barcode)], limit=1)
            if alias:
                raise ValidationError(_('The barcode %s is already used as an alias for product %s.') % (barcode, alias.product_id.display_name))
