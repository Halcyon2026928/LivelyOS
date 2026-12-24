package io.github.halcyon2026928.gt8plivelyos.ui;

import android.animation.Animator;
import android.animation.AnimatorListenerAdapter;
import android.animation.ValueAnimator;
import android.content.Context;
import android.util.AttributeSet;
import android.view.MotionEvent;
import android.view.VelocityTracker;
import android.view.View;
import android.view.ViewConfiguration;
import android.view.animation.DecelerateInterpolator;
import android.widget.FrameLayout;

/**
 * 三页横向翻页容器，内部用「页码浮点位置 position」做唯一状态源：
 * 每页的 translationX = (页索引 - position) * 宽度，拖动和动画都只改 position。
 * 因此动画可以在任意进度被打断并改向，不存在两段动画叠加、也不会跳回起点。
 */
public class SwipePagerFrame extends FrameLayout {

    public interface PagerHost {
        int getPageCount();

        View getPageView(int index);

        /** 停在某一页后回调，用于同步页签状态。 */
        void onPageSettled(int index);
    }

    private final int touchSlop;
    private final int minFlingVelocity;

    private PagerHost host;
    private ValueAnimator animator;
    private VelocityTracker tracker;

    /** 当前页码浮点位置：0 = 首页，1 = 功能，2 = 设置。 */
    private float position;
    private int settledPage;

    private float downX;
    private float downY;
    private float dragStartPosition;
    private boolean dragging;

    public SwipePagerFrame(Context context) {
        this(context, null);
    }

    public SwipePagerFrame(Context context, AttributeSet attrs) {
        this(context, attrs, 0);
    }

    public SwipePagerFrame(Context context, AttributeSet attrs, int defStyle) {
        super(context, attrs, defStyle);
        touchSlop = ViewConfiguration.get(context).getScaledTouchSlop();
        minFlingVelocity = (int) (ViewConfiguration.get(context).getScaledMinimumFlingVelocity()
                * context.getResources().getDisplayMetrics().density);
    }

    public void setPagerHost(PagerHost pagerHost) {
        host = pagerHost;
    }

    /** 首次进入时把位置对齐到当前页，不发动画也不回调。 */
    public void setCurrentPage(int index) {
        cancelAnimation();
        position = index;
        settledPage = index;
        layoutPages();
    }

    /** 外部（点底栏）触发翻页：从当前实时位置起步，正在跑的动画直接被接管。 */
    public void animateTo(int target) {
        if (host == null) return;
        if (target < 0 || target >= host.getPageCount()) return;
        cancelAnimation();
        final float from = position;
        if (Math.abs(target - from) < 0.001f) {
            layoutPages();
            return;
        }
        final ValueAnimator anim = ValueAnimator.ofFloat(from, target);
        long duration = (long) (300 * Math.min(1f, Math.abs(target - from))) + 90;
        anim.setDuration(duration);
        anim.setInterpolator(new DecelerateInterpolator(1.6f));
        anim.addUpdateListener(new ValueAnimator.AnimatorUpdateListener() {
            @Override
            public void onAnimationUpdate(ValueAnimator a) {
                if (animator != anim) return;
                position = (float) a.getAnimatedValue();
                layoutPages();
            }
        });
        anim.addListener(new AnimatorListenerAdapter() {
            @Override
            public void onAnimationEnd(Animator a) {
                if (animator != anim) return;
                animator = null;
                position = target;
                settledPage = target;
                layoutPages();
                if (host != null) host.onPageSettled(target);
            }
        });
        animator = anim;
        anim.start();
    }

    private void cancelAnimation() {
        if (animator != null) {
            ValueAnimator running = animator;
            animator = null;
            running.cancel();
        }
    }

    /** 按浮点位置摆放三页，并让远离屏幕的页不参与绘制。 */
    private void layoutPages() {
        if (host == null) return;
        int width = getWidth() > 0 ? getWidth() : getResources().getDisplayMetrics().widthPixels;
        int count = host.getPageCount();
        for (int i = 0; i < count; i++) {
            View v = host.getPageView(i);
            if (v == null) continue;
            float offset = i - position;
            v.setTranslationX(offset * width);
            v.setVisibility(Math.abs(offset) <= 1.001f ? View.VISIBLE : View.GONE);
        }
    }

    @Override
    protected void onSizeChanged(int w, int h, int oldw, int oldh) {
        super.onSizeChanged(w, h, oldw, oldh);
        layoutPages();
    }

    @Override
    public boolean onInterceptTouchEvent(MotionEvent ev) {
        if (host == null) return false;
        switch (ev.getActionMasked()) {
            case MotionEvent.ACTION_DOWN:
                beginTracking(ev);
                break;
            case MotionEvent.ACTION_MOVE:
                if (!dragging && isHorizontalMove(ev)) {
                    dragging = true;
                    cancelAnimation();
                    dragStartPosition = position;
                    return true;
                }
                break;
            case MotionEvent.ACTION_UP:
            case MotionEvent.ACTION_CANCEL:
                releaseTracking();
                break;
            default:
                break;
        }
        return super.onInterceptTouchEvent(ev);
    }

    @Override
    public boolean onTouchEvent(MotionEvent ev) {
        if (host == null) return false;
        if (tracker != null) tracker.addMovement(ev);
        switch (ev.getActionMasked()) {
            case MotionEvent.ACTION_DOWN:
                beginTracking(ev);
                dragStartPosition = position;
                dragging = true;
                cancelAnimation();
                return true;
            case MotionEvent.ACTION_MOVE:
                dragTo(ev.getX());
                return true;
            case MotionEvent.ACTION_UP:
            case MotionEvent.ACTION_CANCEL:
                settle(ev);
                return true;
            default:
                return true;
        }
    }

    private void beginTracking(MotionEvent ev) {
        downX = ev.getX();
        downY = ev.getY();
        dragging = false;
        if (tracker == null) tracker = VelocityTracker.obtain();
        tracker.clear();
        tracker.addMovement(ev);
    }

    private boolean isHorizontalMove(MotionEvent ev) {
        if (tracker != null) tracker.addMovement(ev);
        float dx = Math.abs(ev.getX() - downX);
        float dy = Math.abs(ev.getY() - downY);
        return dx > touchSlop * 2 && dx > dy * 1.4f;
    }

    private void dragTo(float x) {
        int width = getWidth() > 0 ? getWidth() : 1;
        float next = dragStartPosition - (x - downX) / width;
        int count = host.getPageCount();
        if (next < 0f) {
            next *= 0.32f;
        } else if (next > count - 1) {
            next = (count - 1) + (next - (count - 1)) * 0.32f;
        }
        position = next;
        layoutPages();
    }

    private void settle(MotionEvent ev) {
        int width = getWidth() > 0 ? getWidth() : 1;
        int velocity = 0;
        if (tracker != null) {
            tracker.addMovement(ev);
            tracker.computeCurrentVelocity(1000);
            velocity = (int) tracker.getXVelocity();
        }
        int count = host.getPageCount();
        int target;
        if (Math.abs(velocity) > minFlingVelocity) {
            target = velocity < 0 ? (int) Math.floor(position) + 1 : (int) Math.ceil(position) - 1;
        } else {
            float dragged = Math.abs(position - dragStartPosition);
            target = dragged > 0.22f ? Math.round(position) : Math.round(dragStartPosition);
        }
        if (target < 0) target = 0;
        if (target > count - 1) target = count - 1;
        if (target == settledPage && Math.abs(position - target) < 0.001f) {
            layoutPages();
            releaseTracking();
            return;
        }
        animateTo(target);
        releaseTracking();
    }

    private void releaseTracking() {
        dragging = false;
        if (tracker != null) {
            tracker.recycle();
            tracker = null;
        }
    }
}
