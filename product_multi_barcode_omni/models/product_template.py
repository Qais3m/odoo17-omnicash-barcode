from odoo import models, fields, api, _
from odoo.osv import expression
from odoo.exceptions import ValidationError

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    barcode_alias_ids = fields.One2many('product.barcode.alias', 'product_id', string='Barcode Aliases')
    barcode_alias_search_string = fields.Char(compute='_compute_barcode_alias_search_string', string='Barcode Aliases Search String')

    @api.depends('barcode_alias_ids.name')
    def _compute_barcode_alias_search_string(self):
        for record in self:
            record.barcode_alias_search_string = ','.join(record.barcode_alias_ids.mapped('name'))

    @api.model
    def _name_search(self, name, domain=None, operator='ilike', limit=None, order=None):
        domain = domain or []
        if not name:
            return super()._name_search(name, domain, operator, limit, order)
            
        # 1. البحث بالطريقة الافتراضية لأودو (يبحث في الاسم والباركود الأساسي والرمز)
        res = list(super()._name_search(name, domain, operator, limit, order))
        
        # 2. استخراج المعرفات (IDs) للمنتجات التي تم العثور عليها لتجنب التكرار
        found_ids = [r[0] for r in res]
        
        # 3. حساب العدد المتبقي لجلبه (Limit)
        remaining_limit = limit - len(res) if limit else None
        
        # 4. إذا كان هناك مساحة متبقية في نتائج البحث، ابحث في الباركود البديل
        if remaining_limit is None or remaining_limit > 0:
            alias_domain = expression.AND([
                domain,
                [('barcode_alias_ids.name', operator, name), ('id', 'not in', found_ids)]
            ])
            alias_products = self.search(alias_domain, limit=remaining_limit, order=order)
            
            if alias_products:
                # Odoo 17 uses display_name natively
                res.extend([(p.id, p.display_name) for p in alias_products])
                
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('barcode'):
                vals['barcode'] = vals['barcode'].strip()
        return super(ProductTemplate, self).create(vals_list)

    def write(self, vals):
        if vals.get('barcode'):
            vals['barcode'] = vals['barcode'].strip()
        return super(ProductTemplate, self).write(vals)

    @api.constrains('barcode')
    def _check_barcode_uniqueness(self):
        for record in self:
            if not record.barcode:
                continue
            barcode = record.barcode.strip()
            # Check other templates/products
            # Note: since barcode is often related to variants, we check product.product for completeness
            duplicate = self.env['product.product'].search([('barcode', '=', barcode), ('product_tmpl_id', '!=', record.id)], limit=1)
            if duplicate:
                raise ValidationError(_('The barcode %s is already used as a main barcode for product %s.') % (barcode, duplicate.display_name))

            # Check aliases
            alias = self.env['product.barcode.alias'].search([('name', '=', barcode)], limit=1)
            if alias:
                raise ValidationError(_('The barcode %s is already used as an alias for product %s.') % (barcode, alias.product_id.display_name))
