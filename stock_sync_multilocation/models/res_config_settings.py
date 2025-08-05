from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    stock_quant_sync_enabled = fields.Boolean(
        string="Activar sincronización de stock entre ubicaciones",
        config_parameter='stock_quant_sync.enabled'
    )