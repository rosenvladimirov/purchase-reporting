# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

import logging
from odoo import models

_logger = logging.getLogger(__name__)


class ReportPurchaseLinesXlsx(models.TransientModel):
    _name = 'report.p_line.report_purchase_export_lines_xlsx'
    _inherit = 'report.report_xlsx.abstract'

    def _get_objs_for_report(self, docids, data):
        # active_model = self._context['active_model']
        if data.get('purchase_ids', False):
            docids = data['purchase_ids']
        return self.env['purchase.order'].browse(docids)

    def _get_ws_params(self, wb, data, objects):

        purchase_lines = {
            '1_number': {
                'header': {
                    'value': '#',
                },
                'data': {
                    'value': self._render('n'),
                },
                'width': 12,
            },
            '2_product_name': {
                'header': {
                    'value': 'Product Name',
                },
                'data': {
                    'value': self._render('product_name'),
                },
                'width': 36,
            },
            '3_default_code': {
                'header': {
                    'value': 'Reference',
                },
                'data': {
                    'value': self._render('default_code'),
                },
                'width': 15,
            },
            '4_product_uom': {
                'header': {
                    'value': 'UOM',
                },
                'data': {
                    'value': self._render('product_uom'),
                },
                'width': 10,
            },
            '5_product_uom_qty': {
                'header': {
                    'value': 'Quantity',
                },
                'data': {
                    'value': self._render('product_uom_qty'),
                },
                'width': 10,
                'format': self.format_tcell_right,
            },
        }

        ws_params = {
            'ws_name': 'Purchase lines export',
            'generate_ws_method': '_purchase_lines_report',
            'title': 'Purchase lines reports',
            'wanted_list': [k for k in sorted(
                purchase_lines.keys())],
            'col_specs': purchase_lines,
        }
        return [ws_params]

    def _purchase_lines_report(self, wb, ws, ws_params, data, objects):

        ws.set_portrait()
        ws.fit_to_pages(1, 0)
        ws.set_header(self.xls_headers['standard'])
        ws.set_footer(self.xls_footers['standard'])

        self._set_column_width(ws, ws_params)

        row_pos = 0
        row_pos = self._write_ws_title(ws, row_pos, ws_params, True)

        for o in objects:
            ws.write_row(
                row_pos, 0, ['Date', 'Name', 'Partner'],
                self.format_theader_blue_center)
            ws.write_row(
                row_pos + 1, 0, [o.date_order or ''], self.format_tcell_date_center)
            ws.write_row(
                row_pos + 1, 1, [o.display_name], self.format_tcell_center)
            ws.write_row(
                row_pos + 1, 2, [o.partner_id.display_name], self.format_tcell_center)
            row_pos += 3
            row_pos = self._write_line(
                ws, row_pos, ws_params, col_specs_section='header',
                default_format=self.format_theader_blue_center)
            ws.freeze_panes(row_pos, 0)

            for count, line in enumerate(o.order_line):
                # _logger.info("line %s-%s" % (key, value))
                row_pos = self._write_line(
                    ws, row_pos, ws_params, col_specs_section='data',
                    render_space={
                        'n': count + 1,
                        'product_name': line.product_id.name or '',
                        'default_code': line.product_id.default_code or '',
                        'product_uom': line.product_uom.display_name or '',
                        'product_uom_qty': line.product_qty or 0.00,
                    },
                    default_format=self.format_tcell_left)
