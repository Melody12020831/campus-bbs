import { defineStore } from 'pinia'

import client from '../api/client'

// 帖子浏览与搜索状态管理，涵盖版块列表、帖子列表、热门帖子、搜索结果
export const usePostStore = defineStore('post', {
  state: () => ({
    boards: [],
    boardsLoaded: false,

    posts: [],
    postCount: 0,
    nextPage: null,
    previousPage: null,
    currentPage: 1,

    currentBoard: null,
    boardPosts: [],
    boardPostCount: 0,
    boardNextPage: null,
    boardPreviousPage: null,
    boardCurrentPage: 1,

    hotPosts: [],
    hotPostsByPeriod: {},
    hotLoadedPeriods: {},

    searchResults: [],
    searchCount: 0,
    searchNext: null,
    searchPrevious: null,
    searchPage: 1,
    lastSearchQuery: '',
  }),

  getters: {
    hasNextPage: (state) => Boolean(state.nextPage),
    hasPreviousPage: (state) => Boolean(state.previousPage),
    boardHasNext: (state) => Boolean(state.boardNextPage),
    boardHasPrev: (state) => Boolean(state.boardPreviousPage),
    searchHasNext: (state) => Boolean(state.searchNext),
    searchHasPrev: (state) => Boolean(state.searchPrevious),
  },

  actions: {
    /** 获取版块列表（首次加载后缓存，后续直接返回） */
    async fetchBoards() {
      if (this.boardsLoaded && this.boards.length) return this.boards
      try {
        const data = await client.get('/posts/boards/')
        this.boards = data.results || data
        this.boardsLoaded = true
      } catch {
        this.boards = []
      }
      return this.boards
    },

    /** 获取热门帖子，支持按周期切换和强制刷新 */
    async fetchHotPosts(period = 'week', forceRefresh = false) {
      if (!forceRefresh && this.hotLoadedPeriods[period] && this.hotPostsByPeriod[period]) {
        this.hotPosts = this.hotPostsByPeriod[period]
        return this.hotPosts
      }
      try {
        const data = await client.get('/discovery/hot/', { params: { period } })
        this.hotPosts = data
        this.hotPostsByPeriod[period] = data
        this.hotLoadedPeriods[period] = true
      } catch {
        this.hotPosts = []
      }
      return this.hotPosts
    },

    /** 分页获取帖子列表，支持排序和版块筛选 */
    async fetchPosts({ page = 1, ordering = '-created_at', board = '' } = {}) {
      const params = { page, ordering }
      if (board) params.board = board
      try {
        const data = await client.get('/posts/', { params })
        this.posts = data.results || []
        this.postCount = data.count || 0
        this.nextPage = data.next || null
        this.previousPage = data.previous || null
        this.currentPage = page
      } catch {
        this.posts = []
        this.postCount = 0
      }
    },

    /** 获取版块详情 */
    async fetchBoardDetail(slug) {
      try {
        const data = await client.get(`/posts/boards/${slug}/`)
        this.currentBoard = data
        return data
      } catch {
        this.currentBoard = null
        return null
      }
    },

    /** 分页获取指定版块下的帖子 */
    async fetchBoardPosts({ slug, page = 1, ordering = '-created_at' } = {}) {
      const params = { page, ordering }
      try {
        const data = await client.get('/posts/', { params: { ...params, board: slug } })
        this.boardPosts = data.results || []
        this.boardPostCount = data.count || 0
        this.boardNextPage = data.next || null
        this.boardPreviousPage = data.previous || null
        this.boardCurrentPage = page
      } catch {
        this.boardPosts = []
        this.boardPostCount = 0
      }
    },

    /** 搜索帖子，支持分页 */
    async search({ query, page = 1 } = {}) {
      const params = { q: query, page }
      try {
        const data = await client.get('/discovery/search/', { params })
        this.searchResults = data.results || []
        this.searchCount = data.count || 0
        this.searchNext = data.next || null
        this.searchPrevious = data.previous || null
        this.searchPage = page
        this.lastSearchQuery = query
      } catch {
        this.searchResults = []
        this.searchCount = 0
      }
    },

    /** 加载下一页帖子（从 nextPage URL 解析页码） */
    loadNextPosts() {
      if (!this.nextPage) return
      const url = new URL(this.nextPage, window.location.origin)
      const page = url.searchParams.get('page') || this.currentPage + 1
      return this.fetchPosts({ page })
    },

    /** 加载下一页版块帖子 */
    loadNextBoardPosts() {
      if (!this.boardNextPage) return
      const url = new URL(this.boardNextPage, window.location.origin)
      const page = url.searchParams.get('page') || this.boardCurrentPage + 1
      return this.fetchBoardPosts({ slug: this.currentBoard?.slug, page })
    },

    /** 加载下一页搜索结果 */
    loadNextSearch() {
      if (!this.searchNext) return
      const url = new URL(this.searchNext, window.location.origin)
      const page = url.searchParams.get('page') || this.searchPage + 1
      return this.search({ query: this.lastSearchQuery, page })
    },

    /** 根据 ID 获取单篇帖子（容错，失败返回 null） */
    async fetchPost(id) {
      try {
        const data = await client.get(`/posts/${id}/`)
        return data
      } catch {
        return null
      }
    },
  },
})
