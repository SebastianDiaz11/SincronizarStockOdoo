from odoo import models

class StockChangeProductQty(models.TransientModel):
    _inherit = 'stock.change.product.qty'

    def change_product_qty(self):
        res = super().change_product_qty()

        for wizard in self:
            quant = wizard.quant_id
            if quant and not self.env.context.get('disable_sync'):
                quant._sync_other_locations()
        return res
