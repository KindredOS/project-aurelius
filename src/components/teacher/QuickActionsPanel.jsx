import React from 'react';
import styles from './QuickActionsPanel.module.css';
import { Flag, MessageSquare, Download } from 'lucide-react';

function QuickActionsPanel() {
  return (
    <div className={styles.footerMenu}>
      <button className={styles.iconButton} title="View Flagged Students">
        <Flag size={16} />
      </button>
      <button className={styles.iconButton} title="Send Feedback">
        <MessageSquare size={16} />
      </button>
      <button className={styles.iconButton} title="Export Reports">
        <Download size={16} />
      </button>
    </div>
  );
}

export default QuickActionsPanel;