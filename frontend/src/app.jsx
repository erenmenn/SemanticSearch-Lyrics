import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Search, X, Music, Sparkles, Heart,Award, TrendingUp, Globe2, Music2, Mic2, Users } from 'lucide-react';

const API_BASE_URL = 'http://localhost:5000';

// Komponen input terpisah untuk mencegah re-render parent
const SearchInput = ({ onSearch, inputRef }) => {
  const [localQuery, setLocalQuery] = useState('');

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && localQuery.trim()) {
      onSearch(localQuery);
    }
  };

  const handleSearchClick = () => {
    if (localQuery.trim()) {
      onSearch(localQuery);
    }
  };

  return (
    <div className="relative mb-6">
      <input
        ref={inputRef}
        type="text"
        value={localQuery}
        onChange={(e) => setLocalQuery(e.target.value)}
        onKeyPress={handleKeyPress}
        placeholder="Cari lagu tentang patah hati, bahagia, atau situasi apapun..."
        className="w-full h-14 px-6 pr-16 rounded-full bg-white text-gray-800"
        autoComplete="off"
      />
      <button
        type="button"
        onClick={handleSearchClick}
        className="absolute right-2 top-1/2 -translate-y-1/2 p-3 rounded-full bg-pink-500 hover:bg-pink-600"
      >
        <Search className="w-5 h-5 text-white" />
      </button>
    </div>
  );
};

const TaylorSwiftSearch = () => {
  const [currentPage, setCurrentPage] = useState('search');
  const [searchResults, setSearchResults] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedAlbums, setSelectedAlbums] = useState([]);
  const [showModelCard, setShowModelCard] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const inputRef = useRef(null);

  const albums = [
    { id: 'Reputation', name: 'Reputation', color: 'from-gray-900 to-gray-700', desc: 'An era of reclamation and defiance. Reputation explores themes of public perception, love in the shadows, and finding peace amidst chaos. Dark, bold, and unapologetic.' },
    { id: '1989', name: '1989', color: 'from-sky-400 to-blue-500', desc: 'Taylor\'s full embrace of pop perfection. A sparkling journey through New York lights, new beginnings, and the electric feeling of falling in love in the big city.' },
    { id: 'Red', name: 'Red', color: 'from-red-600 to-red-800', desc: 'Emotions in technicolor. Red captures the intensity of loving and losing, with songs that burn bright with passion, heartbreak, and everything in between.' },
    { id: 'Speak Now', name: 'Speak Now', color: 'from-purple-600 to-purple-800', desc: 'Entirely self-written, this album is pure storytelling magic. Fairytales, heartbreak, and moments of speaking your truth when it matters most.' },
    { id: 'Folklore', name: 'Folklore', color: 'from-gray-400 to-gray-600', desc: 'A woodsy escape into fictional narratives and introspective solitude. Folklore is indie-folk poetry about love triangles, exile, and quiet contemplation.' },
    { id: 'Evermore', name: 'Evermore', color: 'from-amber-700 to-orange-800', desc: 'Folklore\'s sister album, continuing the exploration of storytelling with even deeper emotional complexity and autumnal warmth.' },
    { id: 'Midnights', name: 'Midnights', color: 'from-indigo-900 to-blue-900', desc: 'Thirteen sleepless nights of self-reflection. Midnights dives into anxiety, self-loathing, fantasies, and the stories we tell ourselves at 3am.' },
    { id: 'The Tortured Poets Department', name: 'TTPD', color: 'from-stone-300 to-stone-500', desc: 'Raw, literary, and emotionally devastating. TTPD chronicles heartbreak with poetic intensity and unflinching honesty about lost love.' }
  ];

  const handleSearch = useCallback(async (query) => {
    if (!query.trim()) return;
    
    setHasSearched(true);
    setIsLoading(true);
    
    try {
      const response = await fetch(`${API_BASE_URL}/search`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: query,
          top_k: 10,
          albums: selectedAlbums.length > 0 ? selectedAlbums : undefined,
          use_preprocessing: true,
          use_adaptive_weight: true,
          use_diversity: false,
          verbose: true
        }),
      });

      const data = await response.json();
      if (data.success) {
        setSearchResults(data.results);
      }
    } catch (error) {
      console.error('Search error:', error);
    } finally {
      setIsLoading(false);
    }
  }, [selectedAlbums]);

  const toggleAlbum = useCallback((albumId) => {
    setSelectedAlbums(prev =>
      prev.includes(albumId)
        ? prev.filter(id => id !== albumId)
        : [...prev, albumId]
    );
  }, []);

  const clearFilters = useCallback(() => {
    setSelectedAlbums([]);
  }, []);

  useEffect(() => {
    if (currentPage === 'search' && inputRef.current) {
      inputRef.current.focus();
    }
  }, [currentPage]);

  const Navigation = () => (
    <nav className="relative z-20 flex items-center justify-between px-8 md:px-16 py-6">
      <div className="flex gap-8 md:gap-12 text-xs md:text-sm tracking-widest">
        <button
          onClick={() => setCurrentPage('about')}
          className={`transition-all duration-300 ${
            currentPage === 'about' 
              ? 'text-pink-300 font-bold scale-110 drop-shadow-[0_0_12px_rgba(244,114,182,1)]' 
              : 'text-white/80 hover:text-pink-300 hover:scale-105'
          }`}
        >
          ABOUT
        </button>
        <button
          onClick={() => setCurrentPage('albums')}
          className={`transition-all duration-300 ${
            currentPage === 'albums' 
              ? 'text-purple-300 font-bold scale-110 drop-shadow-[0_0_12px_rgba(216,180,254,1)]' 
              : 'text-white/80 hover:text-purple-300 hover:scale-105'
          }`}
        >
          ALBUMS
        </button>
      </div>
      
      <button
        onClick={() => setCurrentPage('search')}
        className="text-center transition-transform hover:scale-105 duration-300"
      >
        <div className="text-4xl md:text-6xl font-serif italic tracking-wider text-white drop-shadow-[0_0_20px_rgba(255,255,255,0.5)]">
          Tayl<span className="font-bold not-italic">o</span>R
        </div>
        <div className="text-sm md:text-xl tracking-[0.3em] -mt-2 text-white/90">
          Swift <span className="text-xs md:text-sm">search</span>
        </div>
      </button>

      <div className="flex gap-8 md:gap-12 text-xs md:text-sm tracking-widest">
        <button
          onClick={() => setShowModelCard(true)}
          className="text-white/80 hover:text-cyan-300 hover:scale-105 transition-all duration-300"
        >
          MODEL
        </button>
        <button
          onClick={() => setCurrentPage('taylor')}
          className={`transition-all duration-300 ${
            currentPage === 'taylor' 
              ? 'text-rose-300 font-bold scale-110 drop-shadow-[0_0_12px_rgba(253,164,175,1)]' 
              : 'text-white/80 hover:text-rose-300 hover:scale-105'
          }`}
        >
          TAYLOR
        </button>
      </div>
    </nav>
  );

  const SearchPage = React.memo(() => (
    <div className="relative z-10 flex flex-col items-center justify-start min-h-[calc(100vh-100px)] px-6 md:px-12 pt-12 md:pt-24">
      <div className="w-full max-w-4xl mb-6">
        <div className="text-center mb-6 space-y-3">
          <h1 className="text-3xl md:text-4xl font-bold text-white drop-shadow-[0_0_20px_rgba(255,255,255,0.8)]">
            Find Your Perfect Taylor Song
          </h1>
          <p className="text-white/90 text-base md:text-lg font-light leading-relaxed max-w-2xl mx-auto">
            Kamu lagi senang, sedih, atau marah? Mau melampiaskan ke musik?
            <br />
            <span className="text-pink-200 font-medium">Coba dengarkan lagu sesuai kemauanmu</span>
          </p>
        </div>

        <SearchInput onSearch={handleSearch} inputRef={inputRef} />

        <div className="flex flex-wrap gap-3 justify-center mb-3">
          {albums.map(album => (
            <button
              key={album.id}
              onClick={() => toggleAlbum(album.id)}
              className={`px-6 py-2.5 rounded-full text-sm font-medium transition-all duration-300 ${
                selectedAlbums.includes(album.id)
                  ? `bg-gradient-to-r ${album.color} text-white shadow-2xl scale-105 ring-2 ring-white/50`
                  : 'bg-white/20 backdrop-blur-md text-white hover:bg-white/30 hover:scale-105'
              }`}
            >
              {album.name}
            </button>
          ))}
        </div>

        {selectedAlbums.length > 0 && (
          <div className="text-center">
            <button
              onClick={clearFilters}
              className="text-white/80 hover:text-white text-sm underline transition-all duration-300"
            >
              Clear all filters
            </button>
          </div>
        )}
      </div>

      {isLoading && (
        <div className="text-center text-white py-16 w-full max-w-4xl">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-4 border-white/30 border-t-white mb-4"></div>
          <div className="text-xl font-light">Searching for your perfect song...</div>
        </div>
      )}

      {searchResults.length > 0 && !isLoading && (
        <div className="transition-all duration-500 w-full max-w-4xl space-y-6 backdrop-blur-md bg-black/40 rounded-3xl p-8">
          <div className="flex items-center justify-center gap-3 mb-8">
            <Sparkles className="w-6 h-6 text-yellow-300" />
            <h3 className="text-white text-2xl md:text-3xl font-bold">Your Results</h3>
            <Sparkles className="w-6 h-6 text-yellow-300" />
          </div>
          
          <div className="grid gap-4">
            {searchResults.map((result, idx) => (
              <div
                key={idx}
                className="bg-white/10 backdrop-blur-xl rounded-2xl p-6 hover:bg-white/20 transition-all duration-300 hover:scale-[1.02] shadow-2xl border border-white/20 group"
              >
                <div className="flex justify-between items-start mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <Music className="w-5 h-5 text-pink-300" />
                      <h4 className="text-white font-bold text-xl group-hover:text-pink-200 transition-colors">
                        {result.song}
                      </h4>
                    </div>
                    <p className="text-pink-200/80 text-sm font-medium">{result.album}</p>
                  </div>
                  <div className="text-right bg-white/20 rounded-xl px-4 py-2">
                    <div className="text-white text-lg font-bold">
                      {(result.score * 100).toFixed(0)}%
                    </div>
                    <div className="text-white/60 text-xs uppercase tracking-wide">match</div>
                  </div>
                </div>
                
                <p className="text-white/90 text-sm leading-relaxed mb-4 bg-black/20 rounded-lg p-3">
                  {result.emotional_text}
                </p>
                
                <div className="flex flex-wrap gap-2">
                  {result.mood && (
                    <span className="px-3 py-1.5 bg-gradient-to-r from-purple-500/30 to-pink-500/30 backdrop-blur-sm rounded-full text-xs text-white font-medium border border-white/20">
                      {result.mood}
                    </span>
                  )}
                  {result.emotion_category && (
                    <span className="px-3 py-1.5 bg-gradient-to-r from-blue-500/30 to-cyan-500/30 backdrop-blur-sm rounded-full text-xs text-white font-medium border border-white/20">
                      {result.emotion_category}
                    </span>
                  )}
                  {result.genre && (
                    <span className="px-3 py-1.5 bg-gradient-to-r from-green-500/30 to-emerald-500/30 backdrop-blur-sm rounded-full text-xs text-white font-medium border border-white/20">
                      {result.genre}
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  ));

  const AboutPage = () => (
    <div className="relative z-10 min-h-screen px-6 md:px-12 py-12">
      <div className="max-w-4xl mx-auto bg-black/50 backdrop-blur-xl rounded-3xl p-8 md:p-12 shadow-2xl border border-white/20">
        <div className="flex items-center gap-4 mb-8">
          <Heart className="w-10 h-10 text-pink-400" />
          <h1 className="text-4xl md:text-5xl font-bold text-white">About This Project</h1>
        </div>
        
        <div className="space-y-8 text-white/90 leading-relaxed">
          <section className="bg-white/5 rounded-2xl p-6 hover:bg-white/10 transition-all duration-300">
            <h2 className="text-2xl font-bold text-pink-300 mb-4">What is This?</h2>
            <p className="text-lg">
              This is an advanced semantic search engine designed specifically for Taylor Swift's music catalog. Unlike traditional keyword-based search, this system understands the emotional context and meaning behind your queries. Whether you're searching in English or Indonesian, feeling happy or heartbroken, looking for a specific situation or mood, the engine intelligently finds the perfect songs for your moment.
            </p>
          </section>

          <section className="bg-white/5 rounded-2xl p-6 hover:bg-white/10 transition-all duration-300">
            <h2 className="text-2xl font-bold text-purple-300 mb-4">How It Works</h2>
            <p className="text-lg">
              The system uses a dual-field hybrid search approach, combining emotional understanding with descriptive matching. It processes your query through Indonesian slang expansion, detects situational contexts like "nyetir" or "galau", and adaptively weighs different song attributes. The search engine employs FAISS vector similarity search with SBERT embeddings to understand semantic meaning, not just keywords. This means when you search for "lagu buat galau mikirin mantan", it understands you're looking for melancholic post-breakup songs, even if those exact words aren't in the lyrics.
            </p>
          </section>

          <section className="bg-white/5 rounded-2xl p-6 hover:bg-white/10 transition-all duration-300">
            <h2 className="text-2xl font-bold text-cyan-300 mb-4">Features</h2>
            <p className="text-lg">
              The engine supports Indonesian slang like "baper", "bucin", and "galau", automatically expanding them for better results. It includes situation-based mapping for activities like driving, studying, or late-night overthinking. The adaptive weighting system dynamically adjusts how much emphasis to place on emotional versus descriptive aspects based on your query type. You can filter results by album to explore specific eras of Taylor's artistry. The system covers eight major albums with rich metadata including mood, emotional intensity, relationship phase, and situational context for each song.
            </p>
          </section>

          <section className="bg-white/5 rounded-2xl p-6 hover:bg-white/10 transition-all duration-300">
            <h2 className="text-2xl font-bold text-rose-300 mb-4">Why Taylor Swift?</h2>
            <p className="text-lg">
              Taylor Swift's discography is uniquely suited for semantic search because of her exceptional storytelling ability and emotional range. Her songs capture specific moments, feelings, and situations with vivid detail and universal relatability. From the vengeful energy of Reputation to the introspective folksy narratives of Folklore and Evermore, from the pop perfection of 1989 to the midnight confessions of Midnights, her catalog offers something for every emotional state and life situation. This project celebrates that diversity and makes it accessible through intelligent search.
            </p>
          </section>
        </div>
      </div>
    </div>
  );

  const AlbumsPage = () => (
    <div className="relative z-10 min-h-screen px-6 md:px-12 py-12">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-4xl md:text-5xl font-bold text-white mb-12 text-center drop-shadow-[0_0_20px_rgba(255,255,255,0.8)]">
          Album Collection
        </h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {albums.map(album => (
            <div
              key={album.id}
              className="bg-black/40 backdrop-blur-xl rounded-3xl p-8 hover:bg-black/50 transition-all duration-300 hover:scale-[1.02] shadow-2xl border border-white/20 group"
            >
              <div className={`bg-gradient-to-r ${album.color} rounded-2xl p-1 mb-6`}>
                <div className="bg-black/60 rounded-xl p-6">
                  <h2 className="text-3xl font-bold text-white mb-2">{album.name}</h2>
                  <div className="h-1 w-20 bg-white/50 rounded-full"></div>
                </div>
              </div>
              
              <p className="text-white/90 text-base leading-relaxed">
                {album.desc}
              </p>
              
              <button
                onClick={() => toggleAlbum(album.id)}
                className={`mt-6 w-full py-3 rounded-xl font-medium transition-all duration-300 ${
                  selectedAlbums.includes(album.id)
                    ? `bg-gradient-to-r ${album.color} text-white shadow-xl`
                    : 'bg-white/10 text-white hover:bg-white/20'
                }`}
              >
                {selectedAlbums.includes(album.id) ? 'Selected for Search' : 'Select This Album'}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const TaylorPage = () => {
  const [hoveredAward, setHoveredAward] = useState(null);

  const grammyAwards = [
    { year: 2010, category: 'Album of the Year', work: 'Fearless' },
    { year: 2016, category: 'Album of the Year', work: '1989' },
    { year: 2021, category: 'Album of the Year', work: 'Folklore' },
    { year: 2024, category: 'Album of the Year', work: 'Midnights' }
  ];

  const majorAchievements = [
    { 
      icon: Award, 
      title: '14 Grammy Awards', 
      subtitle: 'Termasuk 4 Album of the Year',
      description: 'Rekor artis dengan kemenangan Album of the Year terbanyak dalam sejarah Grammy'
    },
    { 
      icon: Globe2, 
      title: '200+ Juta Album Terjual', 
      subtitle: 'Penjualan Global',
      description: 'Salah satu artis musik terlaris sepanjang masa di seluruh dunia'
    },
    { 
      icon: TrendingUp, 
      title: 'The Eras Tour', 
      subtitle: 'Rekor Tur Konser Dunia',
      description: 'Tur konser dengan pendapatan tertinggi dalam sejarah musik, menciptakan dampak ekonomi signifikan di setiap kota'
    },
    { 
      icon: Music2, 
      title: 'Artis Paling Distream', 
      subtitle: 'Platform Digital',
      description: 'Artis wanita dengan streaming terbanyak di berbagai platform musik digital global'
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-neutral-900 to-stone-900">
      {/* Hero Section */}
      <div className="relative px-6 md:px-12 py-16 md:py-24">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h1 className="text-5xl md:text-7xl font-serif font-light text-white mb-4 tracking-wide">
              Taylor Alison Swift
            </h1>
            <div className="w-24 h-px bg-gradient-to-r from-transparent via-amber-500 to-transparent mx-auto mb-6"></div>
            <p className="text-xl text-gray-400 font-light">Singer-Songwriter | Producer | Cultural Icon</p>
            <p className="text-sm text-gray-500 mt-2">Born December 13, 1989 • Reading, Pennsylvania</p>
          </div>

          {/* Introduction */}
          <div className="max-w-4xl mx-auto mb-20">
            <div className="bg-gradient-to-br from-neutral-800/40 to-neutral-900/40 backdrop-blur-sm rounded-lg p-8 md:p-12 border border-neutral-700/50">
              <p className="text-gray-300 text-lg leading-relaxed mb-6">
                Taylor Alison Swift adalah salah satu artis musik paling berpengaruh di abad ke-21. Dari awal karirnya sebagai penyanyi country di usia muda hingga menjadi ikon pop global, perjalanannya ditandai dengan evolusi artistik yang konsisten, reinvensi yang berani, dan integritas kreatif yang tidak pernah berkompromi.
              </p>
              <p className="text-gray-300 text-lg leading-relaxed">
                Dengan lebih dari 15 tahun berkarir, Taylor telah membuktikan dirinya bukan hanya sebagai penyanyi dan penulis lagu berbakat, tetapi juga sebagai visioner musik yang mampu membentuk industri dan mempengaruhi generasi. Kemampuannya mengubah pengalaman personal menjadi narasi universal telah menciptakan koneksi emosional yang mendalam dengan jutaan penggemar di seluruh dunia.
              </p>
            </div>
          </div>

          {/* Grammy Awards Section */}
          <div className="mb-20">
            <div className="text-center mb-12">
              <h2 className="text-4xl md:text-5xl font-serif font-light text-white mb-3">Grammy Awards</h2>
              <div className="w-16 h-px bg-gradient-to-r from-transparent via-amber-500 to-transparent mx-auto mb-4"></div>
              <p className="text-gray-400">Rekor Historis dalam Industri Musik</p>
            </div>
            
            <div className="max-w-5xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">
              {grammyAwards.map((award, index) => (
                <div 
                  key={index}
                  onMouseEnter={() => setHoveredAward(index)}
                  onMouseLeave={() => setHoveredAward(null)}
                  className="group bg-gradient-to-br from-amber-950/20 to-yellow-950/20 backdrop-blur-sm rounded-lg p-6 border border-amber-900/30 hover:border-amber-700/60 transition-all duration-300"
                >
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <Award className="w-6 h-6 text-amber-500" />
                      <span className="text-3xl font-light text-amber-400">{award.year}</span>
                    </div>
                    <div className="text-amber-500/60 text-sm font-light">#{index + 1}</div>
                  </div>
                  <h3 className="text-white text-xl font-light mb-2">{award.category}</h3>
                  <p className="text-gray-400 italic">"{award.work}"</p>
                </div>
              ))}
            </div>
            <div className="text-center mt-8">
              <p className="text-amber-500/80 text-sm font-light">
                Satu-satunya artis dalam sejarah dengan 4 kemenangan Album of the Year
              </p>
            </div>
          </div>

          {/* Major Achievements */}
          <div className="mb-20">
            <div className="text-center mb-12">
              <h2 className="text-4xl md:text-5xl font-serif font-light text-white mb-3">Pencapaian Utama</h2>
              <div className="w-16 h-px bg-gradient-to-r from-transparent via-amber-500 to-transparent mx-auto"></div>
            </div>
            
            <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {majorAchievements.map((achievement, index) => {
                const Icon = achievement.icon;
                return (
                  <div 
                    key={index}
                    className="group bg-gradient-to-br from-neutral-800/40 to-neutral-900/40 backdrop-blur-sm rounded-lg p-6 border border-neutral-700/50 hover:border-neutral-600 transition-all duration-300 hover:transform hover:-translate-y-1"
                  >
                    <Icon className="w-10 h-10 text-amber-500 mb-4" />
                    <h3 className="text-white text-xl font-light mb-2">{achievement.title}</h3>
                    <p className="text-amber-500/70 text-sm mb-3">{achievement.subtitle}</p>
                    <p className="text-gray-400 text-sm leading-relaxed">{achievement.description}</p>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Career Journey */}
          <div className="mb-20 max-w-5xl mx-auto">
            <div className="bg-gradient-to-br from-neutral-800/40 to-neutral-900/40 backdrop-blur-sm rounded-lg p-8 md:p-12 border border-neutral-700/50">
              <div className="flex items-center gap-3 mb-6">
                <Mic2 className="w-7 h-7 text-amber-500" />
                <h2 className="text-3xl font-serif font-light text-white">Perjalanan Karir</h2>
              </div>
              <div className="space-y-6 text-gray-300 leading-relaxed">
                <p>
                  Taylor Swift menandatangani kontrak rekaman pertamanya di usia 14 tahun, menunjukkan bakat luar biasa yang langsung dikenali oleh industri musik. Album debut self-titled yang dirilis tahun 2006 memperkenalkannya sebagai penulis lagu muda yang cerdas dengan kemampuan bercerita yang matang melampaui usianya.
                </p>
                <p>
                  Album kedua, <em>Fearless</em> (2008), melambungkannya ke status superstar dengan memenangkan Grammy untuk Album of the Year di usia 20 tahun—menjadikannya artis termuda yang meraih penghargaan bergengsi tersebut pada masa itu. Kesuksesan ini menandai awal dari dominasi Taylor di industri musik global.
                </p>
                <p>
                  Sepanjang karirnya, Taylor telah merilis sepuluh album studio yang masing-masing menunjukkan evolusi musikal yang signifikan. Dari country-pop di <em>Red</em>, synth-pop cemerlang di <em>1989</em>, eksperimen elektronik gelap di <em>Reputation</em>, hingga introspeksi indie-folk di <em>Folklore</em> dan <em>Evermore</em>, ia terus membuktikan keberaniannya mengeksplorasi teritori baru tanpa kehilangan identitas artistiknya.
                </p>
                <p>
                  Proyek re-recording album-album awalnya merupakan langkah bisnis yang brilian, menunjukkan komitmennya terhadap kepemilikan karya dan kontrol artistik. Inisiatif ini tidak hanya mengubah cara industri memandang hak artis, tetapi juga menginspirasi musisi lain untuk memperjuangkan kepemilikan atas karya mereka.
                </p>
              </div>
            </div>
          </div>

          {/* Songwriting Excellence */}
          <div className="mb-20 max-w-5xl mx-auto">
            <div className="bg-gradient-to-br from-neutral-800/40 to-neutral-900/40 backdrop-blur-sm rounded-lg p-8 md:p-12 border border-neutral-700/50">
              <div className="flex items-center gap-3 mb-6">
                <Music2 className="w-7 h-7 text-amber-500" />
                <h2 className="text-3xl font-serif font-light text-white">Keunggulan Penulisan Lagu</h2>
              </div>
              <div className="space-y-6 text-gray-300 leading-relaxed">
                <p>
                  Yang membedakan Taylor Swift dari artis-artis sezamannya adalah kemampuan eksepsionalnya mengubah pengalaman pribadi menjadi narasi universal yang resonan dengan jutaan pendengar. Lirik-liriknya dicirikan oleh detail visual yang kaya, permainan kata yang cerdas, dan kejujuran emosional yang mentah namun terasa refined.
                </p>
                <p>
                  Taylor menulis dengan presisi seorang diarist namun dengan keahlian struktural seorang novelis berpengalaman. Setiap lagu adalah cerita lengkap dengan karakter, setting, dan arc emosional yang jelas. Kemampuannya menangkap momen-momen spesifik dan mengubahnya menjadi something utterly relatable adalah keahlian langka yang hanya dimiliki oleh songwriter terbaik di generasinya.
                </p>
                <p>
                  Dari patah hati remaja yang digambarkan dalam "All Too Well" hingga refleksi dewasa tentang insecurity di "Anti-Hero", evolusinya sebagai penulis mencerminkan pertumbuhan sebagai individu. Ia tidak pernah takut vulnerable, dan keberanian untuk terus jujur inilah yang menciptakan koneksi mendalam dengan audiensnya.
                </p>
              </div>
            </div>
          </div>

          {/* Cultural Impact */}
          <div className="max-w-5xl mx-auto">
            <div className="bg-gradient-to-br from-amber-950/20 to-yellow-950/20 backdrop-blur-sm rounded-lg p-8 md:p-12 border border-amber-900/30">
              <div className="flex items-center gap-3 mb-6">
                <Users className="w-7 h-7 text-amber-500" />
                <h2 className="text-3xl font-serif font-light text-white">Dampak Budaya dan Warisan</h2>
              </div>
              <div className="space-y-6 text-gray-300 leading-relaxed">
                <p>
                  Taylor Swift bukan sekadar musisi—ia adalah fenomena budaya yang telah membentuk lanskap musik dan kultur pop kontemporer. Pengaruhnya melampaui musik, mencakup advokasi untuk hak-hak artis, pendidikan politik generasi muda, dan pemberdayaan individu untuk memiliki suara mereka sendiri.
                </p>
                <p>
                  Ia telah menggunakan platformnya secara konsisten untuk memperjuangkan kompensasi yang adil bagi musisi di era streaming, berbicara menentang praktik industri yang eksploitatif, dan mendorong transparansi dalam kontrak rekaman. Posisinya yang vokal tentang isu-isu ini telah menginspirasi perubahan sistemik dalam industri musik.
                </p>
                <p>
                  The Eras Tour, yang menjadi tur konser dengan pendapatan tertinggi dalam sejarah, bukan hanya pencapaian komersial tetapi juga demonstrasi dari dedikasi artistik dan koneksi emosional yang ia bangun dengan penggemar selama hampir dua dekade. Dampak ekonominya terhadap kota-kota yang dikunjungi—dijuluki "Swift-onomics" oleh ekonom—menunjukkan skala pengaruhnya yang luar biasa.
                </p>
                <p>
                  Album-album surprise yang dirilis selama pandemi, <em>Folklore</em> dan <em>Evermore</em>, membawa kegembiraan dan comfort bagi jutaan orang di masa yang sulit. Kemampuannya membaca momen budaya dan merespons dengan karya yang meaningful menunjukkan empati dan awareness yang mendalam.
                </p>
                <p>
                  Sebagai role model bagi jutaan orang, terutama perempuan muda, Taylor Swift mewakili nilai-nilai ketekunan, integritas artistik, dan keberanian untuk terus berkembang. Warisannya akan dikenang bukan hanya untuk musik yang diciptakannya, tetapi juga untuk cara ia mengubah industri dan menginspirasi generasi baru untuk memperjuangkan visi kreatif mereka tanpa kompromi.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

  const ModelCard = () => (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 p-4 md:p-8 animate-fadeIn">
      <div className="bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 rounded-3xl p-8 max-w-2xl w-full relative shadow-2xl border-2 border-cyan-400/30 animate-scaleIn">
        <button
          onClick={() => setShowModelCard(false)}
          className="absolute top-6 right-6 text-gray-400 hover:text-white transition-all hover:scale-110 duration-300 hover:rotate-90"
        >
          <X className="w-7 h-7" />
        </button>
        
        <div className="flex items-center gap-4 mb-8">
          <div className="p-3 bg-cyan-400/20 rounded-xl">
            <Sparkles className="w-8 h-8 text-cyan-400" />
          </div>
          <h2 className="text-3xl md:text-4xl font-bold text-white">Search Model</h2>
        </div>
        
        <div className="space-y-4">
          <div className="bg-gradient-to-r from-cyan-500/10 to-blue-500/10 rounded-2xl p-6 border border-cyan-400/20 hover:border-cyan-400/40 transition-all duration-300">
            <h3 className="text-cyan-300 font-bold text-lg mb-3 flex items-center gap-2">
              <span className="w-2 h-2 bg-cyan-400 rounded-full"></span>
              Neural Architecture
            </h3>
            <p className="text-gray-200 text-sm leading-relaxed">
              The system uses SBERT (Sentence-BERT) with the paraphrase-multilingual-mpnet-base-v2 model. This transformer-based architecture creates 768-dimensional semantic embeddings that capture the deep meaning of text, enabling the system to understand context and emotion beyond simple keyword matching.
            </p>
          </div>

          <div className="bg-gradient-to-r from-purple-500/10 to-pink-500/10 rounded-2xl p-6 border border-purple-400/20 hover:border-purple-400/40 transition-all duration-300">
            <h3 className="text-purple-300 font-bold text-lg mb-3 flex items-center gap-2">
              <span className="w-2 h-2 bg-purple-400 rounded-full"></span>
              Dual-Field Hybrid Search
            </h3>
            <p className="text-gray-200 text-sm leading-relaxed">
              The engine employs two separate FAISS indexes: one for emotional content and one for descriptive attributes. These are combined using adaptive weighting that dynamically adjusts based on your query type. Emotional queries get higher emotional weight, while descriptive queries favor genre and situation matching.
            </p>
          </div>

          <div className="bg-gradient-to-r from-green-500/10 to-emerald-500/10 rounded-2xl p-6 border border-green-400/20 hover:border-green-400/40 transition-all duration-300">
            <h3 className="text-green-300 font-bold text-lg mb-3 flex items-center gap-2">
              <span className="w-2 h-2 bg-green-400 rounded-full"></span>
              Intelligent Preprocessing
            </h3>
            <p className="text-gray-200 text-sm leading-relaxed">
              Your queries are enhanced through Indonesian slang expansion, situational mapping, and semantic enrichment. The system recognizes colloquial terms like "galau", "baper", and "bucin", expanding them into formal emotional descriptors to improve search accuracy across language styles.
            </p>
          </div>

          <div className="bg-gradient-to-r from-rose-500/10 to-orange-500/10 rounded-2xl p-6 border border-rose-400/20 hover:border-rose-400/40 transition-all duration-300">
            <h3 className="text-rose-300 font-bold text-lg mb-3 flex items-center gap-2">
              <span className="w-2 h-2 bg-rose-400 rounded-full"></span>
              Vector Similarity Engine
            </h3>
            <p className="text-gray-200 text-sm leading-relaxed">
              FAISS (Facebook AI Similarity Search) provides lightning-fast vector similarity matching using L2 distance metrics. The system processes queries in real-time, searching through hundreds of pre-computed song embeddings to find the most semantically similar matches to your emotional state or situation.
            </p>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen relative overflow-hidden">
      <div 
        className="fixed inset-0 bg-cover bg-center bg-no-repeat"
        style={{
          backgroundImage: `url('/src/assets/maroon.jpg')`,
          filter: hasSearched ? 'brightness(0.4)' : 'brightness(0.7)'
        }}
      ></div>
      
      <div className={`fixed inset-0 transition-all duration-500 ${
        hasSearched
          ? 'bg-gradient-to-b from-black/60 via-black/50 to-black/70' 
          : 'bg-gradient-to-b from-black/30 via-transparent to-black/40'
      }`}></div>

      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/4 w-64 h-64 bg-pink-500/10 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl animate-pulse delay-1000"></div>
      </div>

      <div className="relative z-10">
        <Navigation />
        {currentPage === 'search' && <SearchPage />}
        {currentPage === 'about' && <AboutPage />}
        {currentPage === 'albums' && <AlbumsPage />}
        {currentPage === 'taylor' && <TaylorPage />}
        {showModelCard && <ModelCard />}
      </div>

      <style>{`
        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        @keyframes scaleIn {
          from { opacity: 0; transform: scale(0.9); }
          to { opacity: 1; transform: scale(1); }
        }

        .animate-fadeIn {
          animation: fadeIn 0.3s ease-out;
        }

        .animate-scaleIn {
          animation: scaleIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        }

        @keyframes pulse {
          0%, 100% { opacity: 0.3; }
          50% { opacity: 0.6; }
        }

        .animate-pulse {
          animation: pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite;
        }

        .delay-1000 {
          animation-delay: 1s;
        }
      `}</style>
    </div>
  );
};

export default TaylorSwiftSearch;