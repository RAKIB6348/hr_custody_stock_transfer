# -*- coding: utf-8 -*-
# from odoo import http


# class HrCustodyStockTransfer(http.Controller):
#     @http.route('/hr_custody_stock_transfer/hr_custody_stock_transfer', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/hr_custody_stock_transfer/hr_custody_stock_transfer/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('hr_custody_stock_transfer.listing', {
#             'root': '/hr_custody_stock_transfer/hr_custody_stock_transfer',
#             'objects': http.request.env['hr_custody_stock_transfer.hr_custody_stock_transfer'].search([]),
#         })

#     @http.route('/hr_custody_stock_transfer/hr_custody_stock_transfer/objects/<model("hr_custody_stock_transfer.hr_custody_stock_transfer"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('hr_custody_stock_transfer.object', {
#             'object': obj
#         })

