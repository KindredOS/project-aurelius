import React, { useEffect, useState } from 'react';
import type { SubjectId } from '../../types';
import { SUBJECT_CONFIG } from '../../config/subjects';
import { MODE } from '../../api/ApiMaster';
import { useSubjectDashboard } from '../../utils/useSubjectDashboard';
import Sidebar from '../../components/student/Sidebar';
import ChatWindow from '../../components/student/ChatWindow';
import TopicHeader from '../../components/student/TopicHeader';
import VisualResources from '../../components/student/VisualResources';
import QuizAssessmentTool from '../../components/student/QuizAssessmentTool';
import GameMenu from '../../components/student/GameMenu';
import AchievementsCard from '../../components/student/AchievementsCard';
import SubscribeModal from '../../components/SubscribeModal';
import AppIcon from '../../components/ui/Icon';
import styles from './SubjectDashboard.module.css';

export interface SubjectDashboardProps {
  subject: SubjectId;
}

export function SubjectDashboard({ subject }: SubjectDashboardProps) {
  const config = SUBJECT_CONFIG[subject];
  const [showSubscribe, setShowSubscribe] = useState(false);
  const [isOffline, setIsOffline] = useState(!navigator.onLine);

  useEffect(() => {
    const updateStatus = () => setIsOffline(!navigator.onLine);
    window.addEventListener('online', updateStatus);
    window.addEventListener('offline', updateStatus);
    return () => {
      window.removeEventListener('online', updateStatus);
      window.removeEventListener('offline', updateStatus);
    };
  }, []);

  const dashboardState = useSubjectDashboard(subject, config.iconMap);
  const {
    selectedTopic,
    setSelectedTopic,
    learningMode,
    setLearningMode,
    chatHistory,
    setChatHistory,
    userInput,
    setUserInput,
    achievements,
    studyStreak,
    topics,
    currentTopicData,
    learningResources,
    loading,
    user,
  } = dashboardState;

  const localPremiumCache = localStorage.getItem('isPremiumCached') === 'true';
  const isEdge = MODE === 'EDGE';
  const isPremium = isEdge || user?.isPremium || localPremiumCache || isOffline;

  useEffect(() => {
    if (user?.isPremium) {
      localStorage.setItem('isPremiumCached', 'true');
    }
  }, [user?.isPremium]);

  const renderProgressBar = (progress: number) => (
    <div className={styles.progressBar}>
      <div className={styles.progressFill} style={{ width: `${progress}%` }} />
    </div>
  );

  const renderMainProgressBar = (progress: number) => (
    <div className={styles.mainProgressBar}>
      <div className={styles.mainProgressFill} style={{ width: `${progress}%` }} />
    </div>
  );

  if (loading) {
    return (
      <div className={styles.loadingContainer} data-subject={subject}>
        Loading {config.displayName} Dashboard...
      </div>
    );
  }

  const topic = topics.find((t: { id: string }) => t.id === selectedTopic) || currentTopicData;
  const isGameFree = config.freeGameAccessIds.includes(selectedTopic);

  return (
    <div className={styles.pageContainer} data-subject={subject}>
      <Sidebar
        title={config.hubTitle}
        studyStreak={studyStreak}
        learningMode={learningMode}
        setLearningMode={setLearningMode}
        topics={topics}
        selectedTopic={selectedTopic}
        setSelectedTopic={setSelectedTopic}
        achievements={achievements}
        renderProgressBar={renderProgressBar}
        styles={styles}
        email={user.email}
        subject={subject}
      />

      <div className={styles.mainContent}>
        <div className={styles.contentSection}>
          <TopicHeader
            topic={topic}
            selectedTopic={selectedTopic}
            renderMainProgressBar={renderMainProgressBar}
            onConceptClick={undefined}
            subject={subject}
            userEmail={user.email}
          />

          {learningMode === 'collaborative' && (
            <ChatWindow
              chatHistory={chatHistory}
              setChatHistory={setChatHistory}
              userInput={userInput}
              setUserInput={setUserInput}
              tutorName={config.tutorName}
              placeholder={config.chatPlaceholder}
              subject={subject}
              user={user}
            />
          )}

          {learningMode === 'assessment' && (
            <QuizAssessmentTool
              content={currentTopicData?.content || config.assessmentFallbackContent}
              subject={subject}
              sectionTitle={currentTopicData?.title || config.assessmentTitle}
              topicId={selectedTopic}
              topicData={topic}
              userEmail={user.email}
            />
          )}

          {learningMode === 'interactive' &&
            (isPremium || isGameFree ? (
              <GameMenu subject={subject} isPremium={isPremium} onLaunch={() => {}} />
            ) : (
              <div className={styles.lockedContent} onClick={() => setShowSubscribe(true)}>
                <div className={styles.lockedOverlay}>
                  <AppIcon name="Lock" size="md" />
                  <span>This interactive project is a Premium feature.</span>
                  <button type="button" className={styles.subscribeButton}>
                    Learn More
                  </button>
                </div>
              </div>
            ))}

          {learningMode === 'visual' &&
            (isPremium ? (
              <VisualResources
                resources={learningResources}
                styles={styles}
                title={config.visualTitle}
              />
            ) : (
              <div className={styles.lockedContent} onClick={() => setShowSubscribe(true)}>
                <div className={styles.lockedOverlay}>
                  <AppIcon name="Lock" size="md" />
                  <span>Visual resources are part of Premium Access.</span>
                  <button type="button" className={styles.subscribeButton}>
                    Unlock
                  </button>
                </div>
              </div>
            ))}

          {learningMode === 'achievements' && (
            <AchievementsCard achievements={achievements} subject={subject} />
          )}
        </div>
      </div>

      {showSubscribe && (
        <SubscribeModal isOpen={true} onClose={() => setShowSubscribe(false)} user={user}>
          <p>Unlock full {config.displayName} games, visual resources, and premium study tools.</p>
        </SubscribeModal>
      )}
    </div>
  );
}

export default SubjectDashboard;
