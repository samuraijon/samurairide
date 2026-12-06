export const REPO = 'https://github.com/samuraijon/samuraibike';

/** Direct "edit this article" link into the GitHub file for a content entry. */
export const editUrl = (collection: string, id: string) =>
  `${REPO}/edit/main/src/content/${collection}/${id}.md`;

/** "Suggest a correction" issue, pre-filled with the article title. */
export const discussUrl = (title: string) =>
  `${REPO}/issues/new?title=${encodeURIComponent(`Correction: ${title}`)}&body=${encodeURIComponent(
    'What is wrong, and where did you check it?\n\n'
  )}`;

export const STATUS_LABEL: Record<string, string> = {
  draft: 'Draft',
  writing: 'In progress',
  live: 'Verified',
};
