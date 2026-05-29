/** @odoo-module **/

import { PosDB } from "@point_of_sale/app/store/db";
import { patch } from "@web/core/utils/patch";

patch(PosDB.prototype, {
    _product_search_string(product) {
        let str = super._product_search_string(...arguments);
        if (product.barcode_alias_search_string) {
            str = str.replace('\n', '');
            str += '|' + product.barcode_alias_search_string.split(',').join('|') + '\n';
        }
        return str;
    },
    add_products(products) {
        super.add_products(...arguments);
        if (!(products instanceof Array)) {
            products = [products];
        }
        for (let i = 0, len = products.length; i < len; i++) {
            const product = products[i];
            if (product.barcode_alias_search_string) {
                const aliases = product.barcode_alias_search_string.split(',');
                for (const alias of aliases) {
                    if (alias && !this.product_by_barcode[alias]) {
                        this.product_by_barcode[alias] = product;
                    }
                }
            }
        }
    }
});
