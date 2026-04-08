import { ArrowUpRight, TrendingUp, Users, Activity } from 'lucide-react';

const iconMap = {
  'Total Events': Activity,
  'Top Action': TrendingUp,
  'Most Active Group': Users,
  'Key Insight': ArrowUpRight,
};

export default function Card({ title, value, description, highlight }) {
  const Icon = iconMap[title];

  return (
    <div className={`glass-card glass-card-hover p-6 group transition-all duration-500 scale-in ${
      highlight ? 'border-primary/40 bg-primary/10' : ''
    }`}>
      <div className="flex justify-between items-start mb-4">
        <p className="text-[10px] font-bold text-secondary-light uppercase tracking-widest opacity-70">
          {title}
        </p>
        {Icon && (
          <div className={`p-2 rounded-xl transition-all duration-300 ${
            highlight ? 'bg-primary text-white shadow-premium' : 'bg-surface-premium text-secondary group-hover:text-primary-light'
          }`}>
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>
      
      {value && (
        <h3 className="text-3xl font-display font-bold text-white tracking-tight mb-2">
          {value}
        </h3>
      )}
      
      {description && (
        <p className="text-xs text-content-subtle font-medium leading-relaxed">
          {description}
        </p>
      )}
    </div>
  );
}
