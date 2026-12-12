import { ReactElement } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Login from './pages/Login'
import Home from './pages/Home'
import BatchOrganize from './pages/BatchOrganize'
import Bookshelf from './pages/Bookshelf'
import Gallery from './pages/Gallery'
import Publications from './pages/Publications'
import XPosts from './pages/XPosts'
import Watermarks from './pages/Watermarks'
import Trash from './pages/Trash'
import GuardInspect from './pages/GuardInspect'
import Ugoira from './pages/Ugoira'
import Compose from './pages/Compose'
import Studio from './pages/Studio'
import ImageGenerate from './pages/ImageGenerate'
import LLMPage from './pages/LLMPage'
import Metadata from './pages/Metadata'
import LoraDataset from './pages/LoraDataset'
import MangaDraft from './pages/MangaDraft'
import MangaImport from './pages/MangaImport'
import BodyBaseSettings from './pages/BodyBaseSettings'
import WardrobeSettings from './pages/WardrobeSettings'
import StyleSets from './pages/StyleSets'
import CharacterImages from './pages/CharacterImages'
import AdultPatterns from './pages/AdultPatterns'
import CharacterDataset from './pages/CharacterDataset'
import Characters from './pages/Characters'
import Chunks from './pages/Chunks'
import Admin from './pages/Admin'
import Help from './pages/Help'
import DbStatus from './pages/DbStatus'
import Selection from './pages/Selection'
import Story from './pages/Story'
import StoryLibrary from './pages/StoryLibrary'
import Writer from './pages/Writer'
import { TaskTray } from './components/TaskStatus'
import NoticeBell from './components/NoticeBell'
import AssistantPanel from './components/AssistantPanel'
import ShortcutHelp from './components/ShortcutHelp'

function ProtectedRoute({ children }: { children: ReactElement }) {
  const { isAuthenticated } = useAuth()
  return isAuthenticated ? children : <Navigate to="/login" replace />
}

function AppRoutes() {
  const { isAuthenticated } = useAuth()
  return (
    <Routes>
      <Route
        path="/login"
        element={isAuthenticated ? <Navigate to="/" replace /> : <Login />}
      />
      <Route
        path="/"
        element={<ProtectedRoute><Home /></ProtectedRoute>}
      />
      <Route
        path="/generate"
        element={<ProtectedRoute><ImageGenerate /></ProtectedRoute>}
      />
      <Route
        path="/metadata"
        element={<ProtectedRoute><Metadata /></ProtectedRoute>}
      />
      <Route
        path="/batch"
        element={<ProtectedRoute><BatchOrganize /></ProtectedRoute>}
      />
      <Route
        path="/llm"
        element={<ProtectedRoute><LLMPage /></ProtectedRoute>}
      />
      <Route
        path="/lora-dataset"
        element={<ProtectedRoute><LoraDataset /></ProtectedRoute>}
      />
      <Route
        path="/character-dataset"
        element={<ProtectedRoute><CharacterDataset /></ProtectedRoute>}
      />
      <Route
        path="/body-base-settings"
        element={<ProtectedRoute><BodyBaseSettings /></ProtectedRoute>}
      />
      <Route
        path="/wardrobe-settings"
        element={<ProtectedRoute><WardrobeSettings /></ProtectedRoute>}
      />
      <Route
        path="/style-sets"
        element={<ProtectedRoute><StyleSets /></ProtectedRoute>}
      />
      <Route
        path="/adult-patterns"
        element={<ProtectedRoute><AdultPatterns /></ProtectedRoute>}
      />
      <Route
        path="/characters"
        element={<ProtectedRoute><Characters /></ProtectedRoute>}
      />
      <Route
        path="/character-images"
        element={<ProtectedRoute><CharacterImages /></ProtectedRoute>}
      />
      <Route
        path="/chunks"
        element={<ProtectedRoute><Chunks /></ProtectedRoute>}
      />
      <Route
        path="/admin"
        element={<ProtectedRoute><Admin /></ProtectedRoute>}
      />
      <Route
        path="/db-status"
        element={<ProtectedRoute><DbStatus /></ProtectedRoute>}
      />
      <Route
        path="/select"
        element={<ProtectedRoute><Selection /></ProtectedRoute>}
      />
      <Route
        path="/story"
        element={<ProtectedRoute><Story /></ProtectedRoute>}
      />
      <Route
        path="/writer"
        element={<ProtectedRoute><Writer /></ProtectedRoute>}
      />
      <Route
        path="/manga-draft"
        element={<ProtectedRoute><MangaDraft /></ProtectedRoute>}
      />
      <Route
        path="/manga-import"
        element={<ProtectedRoute><MangaImport /></ProtectedRoute>}
      />
      <Route
        path="/story-library"
        element={<ProtectedRoute><StoryLibrary /></ProtectedRoute>}
      />
      <Route
        path="/gallery"
        element={<ProtectedRoute><Gallery /></ProtectedRoute>}
      />
      <Route
        path="/bookshelf"
        element={<ProtectedRoute><Bookshelf /></ProtectedRoute>}
      />
      <Route
        path="/publications"
        element={<ProtectedRoute><Publications /></ProtectedRoute>}
      />
      <Route
        path="/x-posts"
        element={<ProtectedRoute><XPosts /></ProtectedRoute>}
      />
      <Route
        path="/watermarks"
        element={<ProtectedRoute><Watermarks /></ProtectedRoute>}
      />
      <Route
        path="/trash"
        element={<ProtectedRoute><Trash /></ProtectedRoute>}
      />
      <Route
        path="/studio"
        element={<ProtectedRoute><Studio /></ProtectedRoute>}
      />
      <Route
        path="/ugoira"
        element={<ProtectedRoute><Ugoira /></ProtectedRoute>}
      />
      <Route
        path="/compose"
        element={<ProtectedRoute><Compose /></ProtectedRoute>}
      />
      <Route
        path="/guard-inspect"
        element={<ProtectedRoute><GuardInspect /></ProtectedRoute>}
      />
      <Route
        path="/help"
        element={<ProtectedRoute><Help /></ProtectedRoute>}
      />
      <Route
        path="/help/:slug"
        element={<ProtectedRoute><Help /></ProtectedRoute>}
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
        {/* ほかのページで始めた処理の状況(どのページにいても出す) */}
        <TaskTray />
        {/* 作業が要ること(バックアップの写し先の空き など。管理者だけ) */}
        <NoticeBell />
        {/* 作業アシスタント(次の操作・ヘルプ。右端から開く) */}
        <AssistantPanel />
        {/* キーボードショートカット(? で一覧、/ で検索欄、F で全画面) */}
        <ShortcutHelp />
      </BrowserRouter>
    </AuthProvider>
  )
}
