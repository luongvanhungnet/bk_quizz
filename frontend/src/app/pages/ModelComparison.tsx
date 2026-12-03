import { Link } from 'react-router';
import { ModelComparisonPanel } from './ModelComparisonPanel';

export default function ModelComparison() {
  return <main className="min-h-screen bg-[#F7F7F8] px-4 py-6 text-[#111827] sm:px-8">
    <div className="mx-auto max-w-6xl space-y-6">
      <Link to="/dashboard" className="text-sm text-slate-600 hover:text-red-700">← Về Dashboard</Link>
      <ModelComparisonPanel />
    </div>
  </main>;
}
