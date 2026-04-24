from odoo import models, fields, api, _
from odoo.exceptions import UserError


class HrCustodyStockTransfer(models.Model):
    _name = 'hr.custody.stock.transfer'
    _description = 'Employee Custody Stock Transfer'

    # 🔹 Sequence name (no change)
    name = fields.Char(default='New', readonly=True)

    # 🔹 Employee tracking (same as before)
    employee_from_id = fields.Many2one('hr.employee', required=True)
    employee_to_id = fields.Many2one('hr.employee', required=True)

    # 🔹 Company auto (same as before)
    company_from_id = fields.Many2one(
        'res.company',
        related='employee_from_id.company_id',
        store=True
    )

    company_to_id = fields.Many2one(
        'res.company',
        related='employee_to_id.company_id',
        store=True
    )

    # 🔥 NEW: Branch (Warehouse) fields
    # 👉 Multi-branch support er jonno add kora hoyeche
    branch_from_id = fields.Many2one(
        'stock.warehouse',
        string='Branch From',
        required=True
    )

    branch_to_id = fields.Many2one(
        'stock.warehouse',
        string='Branch To',
        required=True
    )

    # 🔹 Product info (same)
    product_id = fields.Many2one('product.product', required=True)
    quantity = fields.Float(default=1.0)

    # 🔥 UPDATED: required=True kora hoyeche (important)
    source_location_id = fields.Many2one(
        'stock.location',
        string='Source Location',
        required=True
    )

    destination_location_id = fields.Many2one(
        'stock.location',
        string='Destination Location',
        required=True
    )

    # 🔹 Picking link (same)
    picking_id = fields.Many2one('stock.picking')

    # 🔹 State (same)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('done', 'Done')
    ], default='draft')

    # 🔥 UPDATED: Employee onchange remove (branch will control location)
    # ❌ আগের employee onchange remove করা হয়েছে

    # 🔥 NEW: Branch onchange (VERY IMPORTANT)
    @api.onchange('branch_from_id')
    def _onchange_branch_from_id(self):
        """
        Branch From select করলে automatically
        Source Location set হবে (warehouse stock location)
        """
        if self.branch_from_id:
            self.source_location_id = self.branch_from_id.lot_stock_id

    @api.onchange('branch_to_id')
    def _onchange_branch_to_id(self):
        """
        Branch To select করলে automatically
        Destination Location set হবে
        """
        if self.branch_to_id:
            self.destination_location_id = self.branch_to_id.lot_stock_id

    # 🔹 Sequence create (same)
    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code(
                'hr.custody.stock.transfer') or 'New'
        return super().create(vals)

    # 🔹 Confirm (same)
    def action_confirm(self):
        self.state = 'confirmed'

    # 🔥 UPDATED: Full transfer logic (branch-wise)
    def action_transfer(self):
        for rec in self:

            # 🔴 Validation (NEW)
            if not rec.source_location_id:
                raise UserError(_("Source Location is required"))

            if not rec.destination_location_id:
                raise UserError(_("Destination Location is required"))

            if not rec.product_id:
                raise UserError(_("Product is required"))

            if rec.quantity <= 0:
                raise UserError(_("Quantity must be greater than 0"))

            # 🔥 NEW: picking type from Branch From warehouse
            picking_type = rec.branch_from_id.int_type_id

            if not picking_type:
                raise UserError(_("No internal transfer type found for Branch From"))

            # 🔥 NEW: create picking (branch-based)
            picking = self.env['stock.picking'].create({
                'picking_type_id': picking_type.id,
                'location_id': rec.source_location_id.id,
                'location_dest_id': rec.destination_location_id.id,
                'origin': f"{rec.name} ({rec.employee_from_id.name} → {rec.employee_to_id.name})",
                'company_id': rec.branch_from_id.company_id.id,  # 🔥 important
            })

            # 🔥 NEW: create stock move
            self.env['stock.move'].create({
                'name': rec.product_id.name,
                'product_id': rec.product_id.id,
                'product_uom_qty': rec.quantity,
                'product_uom': rec.product_id.uom_id.id,
                'picking_id': picking.id,
                'location_id': rec.source_location_id.id,
                'location_dest_id': rec.destination_location_id.id,
                'company_id': rec.branch_from_id.company_id.id,  # 🔥 important
            })

            # 🔹 process picking
            picking.action_confirm()
            picking.action_assign()

            # 🔥 OPTIONAL (auto validate)
            # picking.button_validate()

            # 🔹 update record
            rec.picking_id = picking.id
            rec.state = 'done'