export default function Avatar({ src, username, size = 'md', className = '' }) {
  const sizes = { sm: 'w-8 h-8 text-sm', md: 'w-10 h-10 text-base', lg: 'w-20 h-20 text-2xl' }
  const cls = sizes[size] ?? sizes.md
  return src
    ? <img src={src} alt={username} className={`${cls} rounded-full object-cover ${className}`} />
    : <div className={`${cls} rounded-full bg-gray-300 flex items-center justify-center font-bold text-gray-600 ${className}`}>
        {username?.[0]?.toUpperCase() ?? '?'}
      </div>
}
