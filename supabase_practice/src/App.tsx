import React, { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';
import { Agent, Tag } from './types';
import { 
  Search, 
  Copy, 
  Heart, 
  Plus, 
  Tag as TagIcon, 
  User, 
  Clock, 
  ExternalLink,
  Check,
  ChevronRight,
  Filter
} from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import ReactMarkdown from 'react-markdown';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export default function App() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTag, setSelectedTag] = useState<number | null>(null);
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const isConfigured = !!import.meta.env.VITE_SUPABASE_URL && !!import.meta.env.VITE_SUPABASE_ANON_KEY;

  useEffect(() => {
    if (isConfigured) {
      fetchData();
    } else {
      setLoading(false);
    }
  }, [isConfigured]);

  async function fetchData() {
    setLoading(true);
    setError(null);
    try {
      console.log('Fetching data from Supabase...');
      // Fetch Agents with Profiles
      const { data: agentsData, error: agentsError } = await supabase
        .from('agents')
        .select(`
          *,
          profiles:author_id (name)
        `)
        .order('created_at', { ascending: false });

      if (agentsError) {
        console.error('Supabase Agents Error:', agentsError);
        throw agentsError;
      }

      console.log('Agents fetched:', agentsData?.length || 0);

      const { data: tagsData, error: tagsError } = await supabase
        .from('tags')
        .select('*');

      if (tagsError) {
        console.error('Supabase Tags Error:', tagsError);
        // Don't throw here, tags are secondary
      }

      setAgents(agentsData || []);
      setTags(tagsData || []);
    } catch (err: any) {
      console.error('Error fetching data:', err);
      setError(err.message || 'Failed to connect to Supabase. Check your credentials and table permissions.');
    } finally {
      setLoading(false);
    }
  }

  const filteredAgents = agents.filter(agent => {
    const matchesSearch = agent.title.toLowerCase().includes(searchQuery.toLowerCase()) || 
                          agent.description.toLowerCase().includes(searchQuery.toLowerCase());
    // Tag filtering would ideally be done via Supabase join, but for demo:
    return matchesSearch;
  });

  const handleCopy = async (agent: Agent) => {
    try {
      await navigator.clipboard.writeText(agent.content);
      setCopiedId(agent.id);
      
      // Update copy count in Supabase
      await supabase
        .from('agents')
        .update({ copy_count: (agent.copy_count || 0) + 1 })
        .eq('id', agent.id);

      setTimeout(() => setCopiedId(null), 2000);
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  return (
    <div className="min-h-screen bg-[#F8F9FA] text-[#1A1A1A] font-sans selection:bg-emerald-100">
      {/* Header */}
      <header className="sticky top-0 z-40 bg-white/80 backdrop-blur-md border-bottom border-[#E5E7EB]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-emerald-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-lg">A</span>
            </div>
            <h1 className="text-xl font-semibold tracking-tight">Agent Hub</h1>
          </div>
          
          <div className="flex items-center gap-4">
            <button className="p-2 hover:bg-gray-100 rounded-full transition-colors">
              <User className="w-5 h-5 text-gray-600" />
            </button>
            <button className="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-lg font-medium flex items-center gap-2 transition-all shadow-sm active:scale-95">
              <Plus className="w-4 h-4" />
              <span>New Agent</span>
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Sidebar / Filters */}
          <aside className="lg:col-span-3 space-y-6">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input 
                type="text" 
                placeholder="Search agents..." 
                className="w-full pl-10 pr-4 py-2 bg-white border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500 outline-none transition-all"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>

            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3 flex items-center gap-2">
                <Filter className="w-3 h-3" />
                Popular Tags
              </h3>
              <div className="flex flex-wrap gap-2">
                <button 
                  onClick={() => setSelectedTag(null)}
                  className={cn(
                    "px-3 py-1.5 rounded-lg text-sm font-medium transition-all",
                    selectedTag === null ? "bg-emerald-100 text-emerald-700" : "bg-white text-gray-600 hover:bg-gray-100 border border-gray-100"
                  )}
                >
                  All
                </button>
                {tags.map(tag => (
                  <button 
                    key={tag.id}
                    onClick={() => setSelectedTag(tag.id)}
                    className={cn(
                      "px-3 py-1.5 rounded-lg text-sm font-medium transition-all",
                      selectedTag === tag.id ? "bg-emerald-100 text-emerald-700" : "bg-white text-gray-600 hover:bg-gray-100 border border-gray-100"
                    )}
                  >
                    #{tag.name}
                  </button>
                ))}
              </div>
            </div>

            <div className="p-4 bg-emerald-50 rounded-2xl border border-emerald-100">
              <h4 className="text-emerald-900 font-semibold mb-1">Contribute</h4>
              <p className="text-emerald-700 text-sm mb-3">Share your favorite agent prompts with the community.</p>
              <button className="text-sm font-bold text-emerald-600 flex items-center gap-1 hover:underline">
                Learn more <ChevronRight className="w-3 h-3" />
              </button>
            </div>
          </aside>

          {/* Agent List */}
          <div className="lg:col-span-9">
            {!isConfigured ? (
              <div className="bg-amber-50 border border-amber-200 rounded-2xl p-8 text-center">
                <h3 className="text-amber-900 font-bold text-lg mb-2">Supabase Configuration Required</h3>
                <p className="text-amber-700 mb-4">Please add your Supabase credentials to the Secrets panel in AI Studio.</p>
                <div className="bg-white/50 p-4 rounded-xl text-left font-mono text-xs text-amber-800 space-y-2">
                  <p>VITE_SUPABASE_URL="your-project-url"</p>
                  <p>VITE_SUPABASE_ANON_KEY="your-anon-key"</p>
                </div>
              </div>
            ) : error ? (
              <div className="bg-red-50 border border-red-200 rounded-2xl p-8 text-center">
                <h3 className="text-red-900 font-bold text-lg mb-2">Connection Error</h3>
                <p className="text-red-700 mb-4">{error}</p>
                <button 
                  onClick={fetchData}
                  className="px-4 py-2 bg-red-600 text-white rounded-lg font-bold hover:bg-red-700 transition-colors"
                >
                  Retry Connection
                </button>
              </div>
            ) : loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {[1, 2, 3, 4].map(i => (
                  <div key={i} className="h-48 bg-gray-100 animate-pulse rounded-2xl" />
                ))}
              </div>
            ) : filteredAgents.length === 0 ? (
              <div className="bg-white border border-gray-100 rounded-2xl p-12 text-center">
                <div className="w-16 h-16 bg-gray-50 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Search className="w-8 h-8 text-gray-300" />
                </div>
                <h3 className="text-gray-900 font-bold text-lg mb-1">No agents found</h3>
                <p className="text-gray-500">Try adjusting your search or check back later for new agents.</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <AnimatePresence mode="popLayout">
                  {filteredAgents.map((agent) => (
                    <motion.div
                      layout
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, scale: 0.95 }}
                      key={agent.id}
                      className="group bg-white rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-all p-6 flex flex-col cursor-pointer"
                      onClick={() => setSelectedAgent(agent)}
                    >
                      <div className="flex justify-between items-start mb-4">
                        <div className="flex items-center gap-2">
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-[10px] font-bold uppercase rounded tracking-wider">
                            {agent.agent_type || 'General'}
                          </span>
                        </div>
                        <div className="flex items-center gap-3 text-gray-400">
                          <div className="flex items-center gap-1 text-xs">
                            <Heart className="w-3 h-3" />
                            {agent.likes_count}
                          </div>
                          <div className="flex items-center gap-1 text-xs">
                            <Copy className="w-3 h-3" />
                            {agent.copy_count}
                          </div>
                        </div>
                      </div>

                      <h3 className="text-lg font-bold mb-2 group-hover:text-emerald-600 transition-colors">
                        {agent.title}
                      </h3>
                      <p className="text-gray-500 text-sm line-clamp-2 mb-6 flex-grow">
                        {agent.description}
                      </p>

                      <div className="flex items-center justify-between mt-auto pt-4 border-t border-gray-50">
                        <div className="flex items-center gap-2">
                          <div className="w-6 h-6 rounded-full bg-gray-200 flex items-center justify-center">
                            <User className="w-3 h-3 text-gray-500" />
                          </div>
                          <span className="text-xs font-medium text-gray-600">
                            {agent.profiles?.name || 'Anonymous'}
                          </span>
                        </div>
                        <div className="flex items-center gap-1 text-gray-400 text-[10px]">
                          <Clock className="w-3 h-3" />
                          {new Date(agent.created_at).toLocaleDateString()}
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </AnimatePresence>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Agent Detail Modal */}
      <AnimatePresence>
        {selectedAgent && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6">
            <motion.div 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute inset-0 bg-black/40 backdrop-blur-sm"
              onClick={() => setSelectedAgent(null)}
            />
            <motion.div 
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 20 }}
              className="relative w-full max-w-4xl max-h-[90vh] bg-white rounded-3xl shadow-2xl overflow-hidden flex flex-col"
            >
              <div className="p-6 sm:p-8 border-b border-gray-100 flex items-center justify-between bg-white sticky top-0 z-10">
                <div>
                  <h2 className="text-2xl font-bold mb-1">{selectedAgent.title}</h2>
                  <p className="text-gray-500 text-sm">{selectedAgent.description}</p>
                </div>
                <button 
                  onClick={() => setSelectedAgent(null)}
                  className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                >
                  <Plus className="w-6 h-6 rotate-45 text-gray-400" />
                </button>
              </div>

              <div className="flex-grow overflow-y-auto p-6 sm:p-8">
                <div className="flex items-center gap-4 mb-8">
                   <button 
                    onClick={() => handleCopy(selectedAgent)}
                    className={cn(
                      "flex items-center gap-2 px-6 py-3 rounded-xl font-bold transition-all active:scale-95",
                      copiedId === selectedAgent.id 
                        ? "bg-emerald-600 text-white" 
                        : "bg-black text-white hover:bg-gray-800"
                    )}
                  >
                    {copiedId === selectedAgent.id ? <Check className="w-5 h-5" /> : <Copy className="w-5 h-5" />}
                    {copiedId === selectedAgent.id ? "Copied!" : "Copy Agent.md"}
                  </button>
                  <button className="flex items-center gap-2 px-6 py-3 border border-gray-200 rounded-xl font-bold hover:bg-gray-50 transition-all">
                    <Heart className="w-5 h-5" />
                    Like
                  </button>
                </div>

                <div className="prose prose-sm sm:prose-base max-w-none bg-gray-50 p-6 rounded-2xl border border-gray-100 font-mono text-sm leading-relaxed">
                  <ReactMarkdown>{selectedAgent.content}</ReactMarkdown>
                </div>
              </div>

              <div className="p-6 bg-gray-50 border-t border-gray-100 flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-2">
                    <TagIcon className="w-4 h-4 text-gray-400" />
                    <div className="flex gap-2">
                      {['AI', 'Productivity', 'Writing'].map(t => (
                        <span key={t} className="text-xs font-medium text-gray-500 bg-white px-2 py-1 rounded border border-gray-200">
                          #{t}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="text-xs text-gray-400">
                  Last updated {new Date(selectedAgent.created_at).toLocaleDateString()}
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
