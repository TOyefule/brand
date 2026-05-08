import client from './client'

export const createPost = (image, caption, aspectRatio) => {
  const form = new FormData()
  form.append('image', image)
  if (caption) form.append('caption', caption)
  form.append('aspectRatio', aspectRatio)
  return client.post('/posts', form).then(r => r.data)
}

export const getFeed = (cursor) =>
  client.get('/posts/feed', { params: cursor ? { cursor } : {} }).then(r => r.data)

export const getPost = (id) => client.get(`/posts/${id}`).then(r => r.data)

export const getUserPosts = (username) =>
  client.get(`/users/${username}/posts`).then(r => r.data)

export const toggleLike = (id) => client.post(`/posts/${id}/like`).then(r => r.data)
export const toggleSave = (id) => client.post(`/posts/${id}/save`).then(r => r.data)
export const getComments = (id) => client.get(`/posts/${id}/comments`).then(r => r.data)
export const addComment = (id, text) =>
  client.post(`/posts/${id}/comment`, { text }).then(r => r.data)
export const deletePost = (id) => client.delete(`/posts/${id}`).then(r => r.data)
