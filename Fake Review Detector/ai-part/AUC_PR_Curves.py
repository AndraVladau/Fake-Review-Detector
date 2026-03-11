import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

def plot_auc_pr_curves(y_test, y_pred, name):   
    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    fpr, tpr, _ = roc_curve(y_test, y_pred)
    roc_auc = auc(fpr, tpr)
    plt.plot(fpr, tpr, color='blue', lw=2)
    plt.plot([0, 1], [0, 1], 'k--')
    plt.title(f'ROC Curve - {name}\nAUC = {roc_auc:.2f}')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')

    plt.subplot(1, 2, 2)
    precision, recall, _ = precision_recall_curve(y_test, y_pred)
    ap = average_precision_score(y_test, y_pred)
    plt.plot(recall, precision, color='green', lw=2)
    plt.title(f'Precision-Recall Curve - {name}\nAP = {ap:.2f}')
    plt.xlabel('Recall')
    plt.ylabel('Precision')

    plt.tight_layout()
    plt.show()

    
def plot_auc_pr_curves_all_models(model_outputs):
    plt.figure(figsize=(14, 6))

    plt.subplot(1, 2, 1)
    for name, (y_true, y_probs) in model_outputs.items():
        fpr, tpr, _ = roc_curve(y_true, y_probs)
        roc_auc = auc(fpr, tpr)
        plt.plot(fpr, tpr, lw=2, label=f'{name} (AUC = {roc_auc:.2f})')
    plt.plot([0, 1], [0, 1], linestyle='--', color='gray')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curve - All Models')
    plt.legend(loc='lower right')

    plt.subplot(1, 2, 2)
    for name, (y_true, y_probs) in model_outputs.items():
        precision, recall, _ = precision_recall_curve(y_true, y_probs)
        ap = average_precision_score(y_true, y_probs)
        plt.plot(recall, precision, lw=2, label=f'{name} (AP = {ap:.2f})')
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title('Precision-Recall Curve - All Models')
    plt.legend(loc='lower left')

    plt.tight_layout()
    plt.show()

