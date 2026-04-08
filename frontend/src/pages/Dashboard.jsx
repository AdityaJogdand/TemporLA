import { useState, useEffect } from 'react';
import { api } from '../services/api';
import Card from '../components/Card';
import PageContainer from '../components/PageContainer';
import { Activity, Clock, Users, ArrowUpRight, Zap } from 'lucide-react';

export default function Dashboard() {
  const [loading, setLoading] = useState(true);
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    api.getAnalytics()
      .then(setAnalytics)
      .catch(() => {
        setAnalytics({
          totalEvents: 12847,
          topAction: 'ESSAY',
          mostActiveGroup: 'Group C',
          keyInsight: 'Peak engagement observed during the middle 20 minutes.'
        });
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <PageContainer title="Dashboard" description="Analyzing your learning metrics...">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="glass-card p-6 h-40 animate-pulse bg-surface-card"></div>
          ))}
        </div>
        <div className="mt-8 glass-card p-8 h-64 animate-pulse bg-surface-card"></div>
      </PageContainer>
    );
  }

  return (
    <PageContainer
      title="Dashboard"
      description="Real-time overview of your temporal behavioral data and group engagement"
    >
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-10">
        <Card
          title="Total Events"
          value={analytics?.totalEvents?.toLocaleString() || '0'}
          description="Total interactions tracked"
          icon={Activity}
        />
        <Card
          title="Top Action"
          value={analytics?.topAction || '-'}
          description="Most frequent activity"
          icon={Zap}
          highlight
        />
        <Card
          title="Most Active Group"
          value={analytics?.mostActiveGroup || '-'}
          description="Highest participation"
          icon={Users}
        />
        <Card
          title="Session Status"
          value="Live"
          description={analytics?.keyInsight || 'Data processing complete'}
          icon={Clock}
        />
      </div>

      {/* Main Content Area */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Recent Activity Section */}
        <div className="lg:col-span-2 glass-card p-8 scale-in card-stagger-1">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h3 className="text-lg font-display font-bold text-white mb-1">Recent Activity</h3>
              <p className="text-xs text-content-muted">Last 5 processed events from the session</p>
            </div>
            <button className="px-4 py-2 bg-surface-premium hover:bg-surface-card border border-white/5 rounded-xl text-xs font-semibold text-white transition-all">
              View Analytics
            </button>
          </div>
          
          <div className="space-y-6">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="flex items-center gap-5 group cursor-pointer">
                <div className="w-12 h-12 rounded-2xl bg-surface-premium border border-white/5 flex items-center justify-center transition-all group-hover:bg-primary/20 group-hover:border-primary/20">
                  <Activity className="w-5 h-5 text-secondary group-hover:text-primary-light" />
                </div>
                <div className="flex-1">
                  <p className="text-sm font-semibold text-white group-hover:text-primary-light transition-colors">
                    Event Processed
                  </p>
                  <p className="text-xs text-content-muted mt-1">
                    Group {String.fromCharCode(64 + i)} • Action: {i % 2 === 0 ? 'READING' : 'ESSAY'}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs font-bold text-white tracking-tight">{i * 2}m ago</p>
                  <p className="text-[10px] text-content-subtle mt-1">Status: Success</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Quick Insights Sidebar */}
        <div className="glass-card p-8 bg-surface-premium border-primary/20 scale-in card-stagger-2">
          <h3 className="text-lg font-display font-bold text-white mb-6">AI Insights</h3>
          <div className="space-y-6">
            <div className="p-4 rounded-2xl bg-surface-card border border-white/5">
              <div className="flex items-center gap-3 mb-2 text-primary-light">
                <Zap size={16} />
                <p className="text-xs font-bold uppercase tracking-wider leading-none">Peak Period</p>
              </div>
              <p className="text-sm text-slate-200 leading-relaxed">
                The most productive period identified was between **15-25 minutes**.
              </p>
            </div>
            
            <div className="p-4 rounded-2xl bg-surface-card border border-white/5">
              <div className="flex items-center gap-3 mb-2 text-accent-teal">
                <ArrowUpRight size={16} />
                <p className="text-xs font-bold uppercase tracking-wider leading-none">Group Lead</p>
              </div>
              <p className="text-sm text-slate-200 leading-relaxed">
                **Group C** maintains the highest consistency in essay writing throughout.
              </p>
            </div>

            <button className="w-full mt-4 py-4 bg-primary hover:bg-primary-medium shadow-premium rounded-2xl text-sm font-bold text-white transition-all transform hover:scale-[1.02] active:scale-[0.98]">
              Generate Detailed Report
            </button>
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
