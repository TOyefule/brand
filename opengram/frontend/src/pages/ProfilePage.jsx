import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { getProfile, follow, unfollow } from '../api/users'
import { getUserPosts } from '../api/posts'
import Avatar from '../components/shared/Avatar'
import PostGrid from '../components/profile/PostGrid'
import { useAuthStore } from '../store/authStore'

export default function ProfilePage() {
  const { username } = useParams()
  const [profile, setProfile] = useState(null)
  const [posts, setPosts] = useState([])
  const [loading, setLoading] = useState(true)
  const { user: me } = useAuthStore()

  useEffect(() => {
    setLoading(true)
    Promise.all([
      getProfile(username),
      getUserPosts(username),
    ]).then(([p, posts]) => {
      setProfile(p)
      setPosts(posts)
    }).finally(() => setLoading(false))
  }, [username])

  async function handleFollow() {
    if (!profile) return
    const isFollowing = profile.isFollowing
    // Optimistic update
    setProfile(p => ({
      ...p,
      isFollowing: !isFollowing,
      followerCount: isFollowing ? p.followerCount - 1 : p.followerCount + 1,
    }))
    try {
      isFollowing ? await unfollow(profile.id) : await follow(profile.id)
    } catch {
      // Revert on failure
      setProfile(p => ({
        ...p,
        isFollowing,
        followerCount: isFollowing ? p.followerCount + 1 : p.followerCount - 1,
      }))
    }
  }

  if (loading) return (
    <div className="flex justify-center py-16">
      <div className="w-8 h-8 border-2 border-gray-300 border-t-gray-700 rounded-full animate-spin" />
    </div>
  )

  if (!profile) return null

  const isMe = me?.username === username

  return (
    <div>
      {/* Profile header */}
      <div className="px-4 py-6 flex items-start gap-6 md:gap-12">
        <Avatar src={profile.avatarUrl} username={profile.username} size="lg" />

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-3 mb-4 flex-wrap">
            <h1 className="text-xl font-semibold">{profile.username}</h1>
            {!isMe && (
              <button
                onClick={handleFollow}
                className={`px-4 py-1.5 text-sm font-semibold rounded ${
                  profile.isFollowing
                    ? 'border border-gray-300 text-gray-800 hover:bg-gray-50'
                    : 'bg-blue-500 text-white hover:bg-blue-600'
                }`}
              >
                {profile.isFollowing ? 'Following' : 'Follow'}
              </button>
            )}
          </div>

          <div className="flex gap-6 mb-3 text-sm">
            <span><strong>{profile.postCount}</strong> posts</span>
            <span><strong>{profile.followerCount}</strong> followers</span>
            <span><strong>{profile.followingCount}</strong> following</span>
          </div>

          {profile.bio && <p className="text-sm whitespace-pre-line">{profile.bio}</p>}
          {profile.websiteUrl && (
            <a href={profile.websiteUrl} className="text-sm text-blue-900 font-semibold" target="_blank" rel="noreferrer">
              {profile.websiteUrl.replace(/^https?:\/\//, '')}
            </a>
          )}
        </div>
      </div>

      <div className="border-t border-gray-200" />
      <PostGrid posts={posts} />
    </div>
  )
}
