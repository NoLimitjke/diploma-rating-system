import xlrd

wb = xlrd.open_workbook('data/Группа 1.xls')
sheet = wb.sheet_by_index(0)
print(f'Rows: {sheet.nrows}, Cols: {sheet.ncols}')
for row in range(0, 15):
    row_data = [sheet.cell_value(row, col) for col in range(min(12, sheet.ncols))]
    print(f'Row {row}: {row_data}')