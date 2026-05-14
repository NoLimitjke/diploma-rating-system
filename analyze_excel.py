import xlrd

def analyze_file(filename, output_file):
    wb = xlrd.open_workbook(filename, encoding_override='utf-8')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for sheet_idx in range(len(wb.sheet_names())):
            sheet = wb.sheet_by_index(sheet_idx)
            f.write(f"\n=== {filename} - Sheet: {sheet.name} ===\n")
            f.write(f"Rows: {sheet.nrows}, Cols: {sheet.ncols}\n\n")
            
            for r in range(sheet.nrows):
                row = []
                for c in range(min(sheet.ncols, 25)):
                    val = sheet.cell_value(r, c)
                    if val and str(val).strip():
                        row.append(str(val)[:50].strip())
                if row:
                    f.write(f"Row {r}: {' | '.join(row)}\n")

analyze_file('Группа 1.xls', 'analysis_grades.txt')
analyze_file('Группа 2.xls', 'analysis_grades2.txt')
analyze_file('План АСУ-22-1б.xls', 'analysis_curriculum.txt')
print("Analysis complete!")