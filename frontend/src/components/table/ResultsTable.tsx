import { useMemo, useState } from 'react';
import { Search, ArrowUpDown, ArrowUp, ArrowDown, Download, ChevronLeft, ChevronRight } from 'lucide-react';
import { cn } from '../../utils';
import { Button } from '../ui';
import type { StudentCalculationResult, SortConfig, FilterConfig, GradeDisplayMap } from '../../types';

interface ResultsTableProps {
  results: StudentCalculationResult[];
  onExport: () => void;
}

const gradeDisplayMap: GradeDisplayMap = {
  excellent: 'Отлично',
  good: 'Хорошо',
  satisfactory: 'Удовлетворительно',
  pass: 'Зачёт',
  not_defined: 'Н/Д',
};

export function ResultsTable({ results, onExport }: ResultsTableProps) {
  const [sortConfig, setSortConfig] = useState<SortConfig>({ key: 'student_name', direction: 'asc' });
  const [filterConfig, setFilterConfig] = useState<FilterConfig>({ search: '', qualified: null });
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 20;

  const filteredAndSortedResults = useMemo(() => {
    let filtered = [...results];

    if (filterConfig.search) {
      const search = filterConfig.search.toLowerCase();
      filtered = filtered.filter(
        (r) =>
          r.student_name.toLowerCase().includes(search) ||
          r.student_number.toString().includes(search)
      );
    }

    if (filterConfig.qualified !== null) {
      filtered = filtered.filter((r) => r.qualified === filterConfig.qualified);
    }

    filtered.sort((a, b) => {
      const aVal = a[sortConfig.key as keyof StudentCalculationResult];
      const bVal = b[sortConfig.key as keyof StudentCalculationResult];

      if (aVal === null || aVal === undefined) return 1;
      if (bVal === null || bVal === undefined) return -1;

      if (typeof aVal === 'string' && typeof bVal === 'string') {
        return sortConfig.direction === 'asc'
          ? aVal.localeCompare(bVal)
          : bVal.localeCompare(aVal);
      }

      if (typeof aVal === 'number' && typeof bVal === 'number') {
        return sortConfig.direction === 'asc' ? aVal - bVal : bVal - aVal;
      }

      return 0;
    });

    return filtered;
  }, [results, sortConfig, filterConfig]);

  const totalPages = Math.ceil(filteredAndSortedResults.length / pageSize);
  const paginatedResults = filteredAndSortedResults.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );

  const handleSort = (key: string) => {
    setSortConfig((prev) => ({
      key,
      direction: prev.key === key && prev.direction === 'asc' ? 'desc' : 'asc',
    }));
  };

  const SortIcon = ({ column }: { column: string }) => {
    if (sortConfig.key !== column) return <ArrowUpDown className="w-3 h-3 text-gray-300" />;
    return sortConfig.direction === 'asc' ? (
      <ArrowUp className="w-3 h-3 text-gray-500" />
    ) : (
      <ArrowDown className="w-3 h-3 text-gray-500" />
    );
  };

  const qualifiedCount = results.filter((r) => r.qualified).length;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Поиск по ФИО или номеру..."
            value={filterConfig.search}
            onChange={(e) => setFilterConfig({ ...filterConfig, search: e.target.value })}
            className="w-full pl-9 pr-4 py-2 text-sm border border-gray-200 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-200"
          />
        </div>
        <div className="flex items-center gap-2">
          <Button variant="secondary" size="sm" onClick={onExport}>
            <Download className="w-4 h-4" />
            Скачать отчёт
          </Button>
        </div>
      </div>

      <div className="flex items-center gap-4 p-3 bg-gray-50 rounded-lg">
        <div className="text-sm">
          <span className="text-gray-500">Всего студентов:</span>{' '}
          <span className="font-medium text-gray-900">{results.length}</span>
        </div>
        <div className="w-px h-4 bg-gray-200" />
        <div className="text-sm">
          <span className="text-gray-500">Имеют право:</span>{' '}
          <span className="font-medium text-green-600">{qualifiedCount}</span>
        </div>
        <div className="w-px h-4 bg-gray-200" />
        <div className="text-sm">
          <span className="text-gray-500">Отказано:</span>{' '}
          <span className="font-medium text-red-600">{results.length - qualifiedCount}</span>
        </div>
      </div>

      <div className="border border-gray-100 rounded-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50/50">
              <tr>
                <th className="px-4 py-3 text-left">
                  <button
                    onClick={() => handleSort('student_name')}
                    className="flex items-center gap-2 font-medium text-gray-500 hover:text-gray-700"
                  >
                    ФИО студента
                    <SortIcon column="student_name" />
                  </button>
                </th>
                <th className="px-4 py-3 text-left">
                  <button
                    onClick={() => handleSort('gpa')}
                    className="flex items-center gap-2 font-medium text-gray-500 hover:text-gray-700"
                  >
                    Средний балл
                    <SortIcon column="gpa" />
                  </button>
                </th>
                <th className="px-4 py-3 text-left font-medium text-gray-500">Статус</th>
                <th className="px-4 py-3 text-left font-medium text-gray-500">Причина отказа</th>
                <th className="px-4 py-3 text-left font-medium text-gray-500">Гос. экзамен</th>
                <th className="px-4 py-3 text-left font-medium text-gray-500">ВКР</th>
              </tr>
            </thead>
            <tbody>
              {paginatedResults.map((result) => (
                <tr key={result.student_id} className="border-t border-gray-50 hover:bg-gray-50/50">
                  <td className="px-4 py-3">
                    <div>
                      <p className="font-medium text-gray-900">{result.student_name}</p>
                      <p className="text-xs text-gray-500">№ {result.student_number}</p>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <span className={cn(
                      'font-medium',
                      result.gpa && result.gpa >= 4.75 ? 'text-green-600' : 'text-gray-600'
                    )}>
                      {result.gpa?.toFixed(2) ?? '—'}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <span className={cn(
                      'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                      result.qualified
                        ? 'bg-green-50 text-green-700'
                        : 'bg-red-50 text-red-700'
                    )}>
                      {result.qualified ? 'Да' : 'Нет'}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    {result.reasons.length > 0 ? (
                      <ul className="space-y-1">
                        {result.reasons.map((reason, i) => (
                          <li key={i} className="text-xs text-gray-500">
                            • {reason}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <span className="text-gray-400">—</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {result.state_exam_grade ? (
                      <span className={cn(
                        'text-xs px-2 py-1 rounded',
                        result.state_exam_grade === 'excellent'
                          ? 'bg-green-50 text-green-700'
                          : 'bg-gray-100 text-gray-600'
                      )}>
                        {gradeDisplayMap[result.state_exam_grade]}
                      </span>
                    ) : (
                      <span className="text-gray-400">—</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {result.vkr_grade ? (
                      <span className={cn(
                        'text-xs px-2 py-1 rounded',
                        result.vkr_grade === 'excellent'
                          ? 'bg-green-50 text-green-700'
                          : 'bg-gray-100 text-gray-600'
                      )}>
                        {gradeDisplayMap[result.vkr_grade]}
                      </span>
                    ) : (
                      <span className="text-gray-400">—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {totalPages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-gray-100">
            <p className="text-xs text-gray-500">
              Страница {currentPage} из {totalPages}
            </p>
            <div className="flex items-center gap-1">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                disabled={currentPage === 1}
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                const page = i + 1;
                return (
                  <button
                    key={page}
                    onClick={() => setCurrentPage(page)}
                    className={cn(
                      'w-8 h-8 text-xs rounded-md transition-colors',
                      currentPage === page
                        ? 'bg-gray-900 text-white'
                        : 'text-gray-600 hover:bg-gray-100'
                    )}
                  >
                    {page}
                  </button>
                );
              })}
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                disabled={currentPage === totalPages}
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}