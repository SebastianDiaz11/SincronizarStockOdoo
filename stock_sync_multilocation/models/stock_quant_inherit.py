from odoo import models, api

class StockQuant(models.Model):
    _inherit = 'stock.quant'

    @api.model
    def create(self, vals):
        res = super().create(vals)
        if not self.env.context.get('disable_sync'):
            res._sync_other_locations()
        return res

    def write(self, vals):
        res = super().write(vals)
        if not self.env.context.get('disable_sync'):
            self._sync_other_locations()
        return res

    def _sync_other_locations(self):
        # Revisar si la sincronización está habilitada en la configuración
        if not self.env['ir.config_parameter'].sudo().get_param('stock_quant_sync.enabled', default='False') == 'True':
            return

        # Ubicaciones a sincronizar
        sync_locations = [
            'E-Com/Stock',
            'FRAVE/EXISTENCIAS',
            'PROVC/Existencias'
        ]

        for quant in self:
            location_name = quant.location_id.complete_name
            if location_name not in sync_locations:
                continue

            for loc in self.env['stock.location'].search([]):
                if loc.complete_name in sync_locations and loc.id != quant.location_id.id:
                    synced_quant = self.env['stock.quant'].search([
                        ('product_id', '=', quant.product_id.id),
                        ('location_id', '=', loc.id)
                    ], limit=1)

                    if synced_quant:
                        synced_quant.with_context(disable_sync=True).quantity = quant.quantity
                    else:
                        quant_to_update = self.env['stock.quant'].search([
                            ('product_id', '=', quant.product_id.id),
                            ('location_id', '=', loc.id)
                        ], limit=1)

                        if quant_to_update:
                            self.env['stock.change.product.qty'].create({
                                'quant_id': quant_to_update.id,
                                'new_quantity': quant.quantity,
                            }).change_product_qty()
