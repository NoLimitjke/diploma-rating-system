import { useState, useMemo } from 'react';
import { ChevronDown, ChevronUp, ArrowUpDown, ArrowUp, ArrowDown, Search, ChevronLeft, ChevronRight } from 'lucide-react';
import { cn } from '../../utils';
import { Button } from '../ui';
import type { StudentResult } from '../../types/analyze';

interface AnalyzeTableProps {
  students: StudentResult[];
}

type SortKey = 'student_name' | 'gpa';
type FilterValue = 'all' | 'red' | 'not_red';

export function AnalyzeTable({ students }: AnalyzeTableProps) {
  const [sortKey, setSortKey] = useState<SortKey>('student_name');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc');
  const [filter, setFilter] = useState<FilterValue>('all');
  const [search, setSearch] = useState('');
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const filtered = useMemo(() => {
    let list = [...students];
    if (filter === 'red') list = list.filter((s) => s.is_red_diploma_eligible);
    if (filter === 'not_red') list = list.filter((s) => !s.is_red_diploma_eligible);
    if (search) {
      const q = search.toLowerCase();
      list = list.filter((s) => s.student_name.toLowerCase().includes(q));
    }
    list.sort((a, b) => {
      if (sortKey === 'student_name') {
        return sortDir === 'asc'
          ? a.student_name.localeCompare(b.student_name)
          : b.student_name.localeCompare(a.student_name);
      }
      const ag = a.gpa ?? 0;
      const bg = b.gpa ?? 0;
      return sortDir === 'asc' ? ag - bg : bg - ag;
    });
    return list;
  }, [students, sortKey, sortDir, filter, search]);

  const totalPages = Math.ceil(filtered.length / pageSize);
  const paginated = filtered.slice((page - 1) * pageSize, page * pageSize);

  const toggleSort = (key: SortKey) => {
    if (sortKey === key) setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'));
    else { setSortKey(key); setSortDir('asc'); }
  };

  const SortIcon = ({ column }: { column: SortKey }) => {
    if (sortKey !== column) return <ArrowUpDown className="w-3 h-3 text-gray-300" />;
    return sortDir === 'asc' ? <ArrowUp className="w-3 h-3 text-gray-500" /> : <ArrowDown className="w-3 h-3 text-gray-500" />;
  };

  return (
    <div className="space-y-4">
      {/* Filter bar */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 max-w-xs">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
            placeholder="Поиск по ФИО..."
            className="w-full pl-9 pr-4 py-2 text-sm border border-gray-200 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-200"
          />
        </div>
        <div className="flex gap-1 bg-gray-100 rounded-lg p-0.5">
          {(['all', 'red', 'not_red'] as const).map((v) => (
            <button
              key={v}
              onClick={() => { setFilter(v); setPage(1); }}
              className={cn(
                'px-3 py-1.5 text-xs font-medium rounded-md transition-colors',
                filter === v ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700'
              )}
            >
              {v === 'all' ? 'Все' : v === 'red' ? 'Претенденты' : 'Не претенденты'}
            </button>
          ))}
        </div>
      </div>

      {/* Stats */}
      <div className="flex items-center gap-4 text-sm">
        <span className="text-gray-500">Всего: <strong>{students.length}</strong></span>
        <span className="text-green-600">Претендентов: <strong>{students.filter((s) => s.is_red_diploma_eligible).length}</strong></span>
        <span className="text-red-600">Отказ: <strong>{students.filter((s) => !s.is_red_diploma_eligible).length}</strong></span>
      </div>

      {/* Table */}
      <div className="border border-gray-100 rounded-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50/50">
              <tr>
                <th className="px-4 py-3 text-left">
                  <button onClick={() => toggleSort('student_name')} className="flex items-center gap-2 font-medium text-gray-500 hover:text-gray-700">
                    ФИО студента <SortIcon column="student_name" />
                  </button>
                </th>
                <th className="px-4 py-3 text-left">
                  <button onClick={() => toggleSort('gpa')} className="flex items-center gap-2 font-medium text-gray-500 hover:text-gray-700">
                    Средний балл <SortIcon column="gpa" />
                  </button>
                </th>
                <th className="px-4 py-3 text-left font-medium text-gray-500">Статус</th>
                <th className="px-4 py-3 text-left font-medium text-gray-500">Причина</th>
                <th className="px-4 py-3 w-10" />
              </tr>
            </thead>
            <tbody>
              {paginated.map((s) => (
                <>
                  <tr
                    key={s.student_id}
                    onClick={() => setExpandedId(expandedId === s.student_id ? null : s.student_id)}
                    className="border-t border-gray-50 hover:bg-gray-50/50 cursor-pointer"
                  >
                    <td className="px-4 py-3 font-medium text-gray-900">{s.student_name}</td>
                    <td className="px-4 py-3">
                      <span className={cn('font-medium', s.gpa && s.gpa >= 4.75 ? 'text-green-600' : 'text-gray-600')}>
                        {s.gpa?.toFixed(2) ?? '—'}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={cn(
                          'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                          s.is_red_diploma_eligible ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'
                        )}
                      >
                        {s.is_red_diploma_eligible ? 'Да' : 'Нет'}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-xs text-gray-500 max-w-xs truncate">{s.reason || '—'}</td>
                    <td className="px-4 py-3">
                      {expandedId === s.student_id ? <ChevronUp className="w-4 h-4 text-gray-400" /> : <ChevronDown className="w-4 h-4 text-gray-400" />}
                    </td>
                  </tr>
                  {expandedId === s.student_id && (
                    <tr key={`${s.student_id}-details`}>
                      <td colSpan={5} className="px-4 py-3 bg-gray-50/30">
                        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2">
                          {s.grades.map((g, i) => (
                            <div key={i} className="flex items-center gap-2 text-xs bg-white rounded px-2 py-1.5 border border-gray-100">
                              <span className="text-gray-900 flex-1 truncate" title={g.discipline_name}>
                                {g.discipline_name}
                              </span>
                              <span
                                className={cn(
                                  'shrink-0 px-1.5 py-0.5 rounded font-medium',
                                  g.grade === 'excellent' ? 'bg-green-50 text-green-700' :
                                  g.grade === 'good' ? 'bg-blue-50 text-blue-700' :
                                  g.grade === 'satisfactory' ? 'bg-red-50 text-red-700' :
                                  'bg-gray-50 text-gray-500'
                                )}
                              >
                                {g.grade_display}
                              </span>
                            </div>
                          ))}
                        </div>
                      </td>
                    </tr>
                  )}
                </>
              ))}
            </tbody>
          </table>
        </div>

        {totalPages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-gray-100">
            <p className="text-xs text-gray-500">Страница {page} из {totalPages}</p>
            <div className="flex items-center gap-1">
              <Button variant="ghost" size="sm" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>
                <ChevronLeft className="w-4 h-4" />
              </Button>
              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => i + 1).map((p) => (
                <button
                  key={p}
                  onClick={() => setPage(p)}
                  className={cn(
                    'w-8 h-8 text-xs rounded-md transition-colors',
                    page === p ? 'bg-gray-900 text-white' : 'text-gray-600 hover:bg-gray-100'
                  )}
                >
                  {p}
                </button>
              ))}
              <Button variant="ghost" size="sm" onClick={() => setPage((p) => p + 1)} disabled={page === totalPages}>
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
