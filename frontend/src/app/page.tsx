'use client'

export default function Dashboard() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Navigation */}
      <nav className="bg-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-indigo-600">
                AI Marketing Suite
              </h1>
            </div>
            <div className="flex items-center space-x-4">
              <button className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700">
                New Campaign
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <StatCard title="Content Generated" value="1,234" trend="+12%" />
          <StatCard title="Videos Created" value="56" trend="+8%" />
          <StatCard title="Social Posts" value="892" trend="+24%" />
          <StatCard title="Backlinks Built" value="456" trend="+15%" />
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <QuickAction icon="✍️" title="Generate Content" />
            <QuickAction icon="🎬" title="Create Video" />
            <QuickAction icon="📧" title="Send Email" />
            <QuickAction icon="📱" title="Post to Social" />
            <QuickAction icon="📊" title="SEO Analysis" />
            <QuickAction icon="🔗" title="Build Backlinks" />
            <QuickAction icon="📈" title="View Analytics" />
            <QuickAction icon="⚙️" title="Settings" />
          </div>
        </div>

        {/* Recent Activity */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">Recent Content</h2>
            <div className="space-y-3">
              <ActivityItem
                type="Blog Post"
                title="10 Ways to Boost Your Marketing"
                time="2 hours ago"
              />
              <ActivityItem
                type="Ad Copy"
                title="Facebook Ad Campaign #23"
                time="5 hours ago"
              />
              <ActivityItem
                type="Social Post"
                title="Instagram Product Launch"
                time="1 day ago"
              />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">Campaign Performance</h2>
            <div className="space-y-4">
              <PerformanceBar label="Email Open Rate" value={45} />
              <PerformanceBar label="Social Engagement" value={68} />
              <PerformanceBar label="SEO Ranking" value={72} />
              <PerformanceBar label="Video Views" value={85} />
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}

function StatCard({ title, value, trend }: { title: string; value: string; trend: string }) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="text-sm text-gray-600 mb-1">{title}</div>
      <div className="text-3xl font-bold text-gray-900">{value}</div>
      <div className="text-sm text-green-600 mt-2">{trend}</div>
    </div>
  )
}

function QuickAction({ icon, title }: { icon: string; title: string }) {
  return (
    <button className="flex flex-col items-center p-4 bg-indigo-50 rounded-lg hover:bg-indigo-100 transition-colors">
      <div className="text-3xl mb-2">{icon}</div>
      <div className="text-sm font-medium text-gray-700">{title}</div>
    </button>
  )
}

function ActivityItem({ type, title, time }: { type: string; title: string; time: string }) {
  return (
    <div className="flex items-start p-3 bg-gray-50 rounded-lg">
      <div className="flex-1">
        <div className="text-xs text-indigo-600 font-medium mb-1">{type}</div>
        <div className="text-sm font-medium text-gray-900">{title}</div>
        <div className="text-xs text-gray-500 mt-1">{time}</div>
      </div>
    </div>
  )
}

function PerformanceBar({ label, value }: { label: string; value: number }) {
  return (
    <div>
      <div className="flex justify-between text-sm mb-1">
        <span className="text-gray-700">{label}</span>
        <span className="font-semibold text-gray-900">{value}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className="bg-indigo-600 h-2 rounded-full"
          style={{ width: `${value}%` }}
        />
      </div>
    </div>
  )
}
