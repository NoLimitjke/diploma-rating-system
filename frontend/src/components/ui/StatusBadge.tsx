import { cn } from '../../utils';

interface StatusBadgeProps {
  status: 'success' | 'error' | 'pending' | 'processing';
  children: React.ReactNode;
  className?: string;
}

const statusStyles = {
  success: 'bg-green-50 text-green-700',
  error: 'bg-red-50 text-red-700',
  pending: 'bg-gray-100 text-gray-600',
  processing: 'bg-blue-50 text-blue-700',
};

export function StatusBadge({ status, children, className }: StatusBadgeProps) {
  return (
    <span className={cn('inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium', statusStyles[status], className)}>
      {children}
    </span>
  );
}