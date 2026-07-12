
import numpy as np
from math import pi, sin, cos
import time

import Phys
from IK import doArmIK

def manageGrab(self):
    for pn in self.actPlayers:
        updateGrab(self, pn)

def updateGrab(self, pn):
    grabTrans = 0.15

    a = self.players[pn]
    if a['grab'] == 0: return

    armU = a['b1'].children[0].children[0]

    if a['grab'] < 0:
        grabTime = time.time() + a['grab']
        if grabTime < grabTrans:
            i = a['rig'].interpTree(a['grabPose'], armU.exportPose(), grabTime/grabTrans)
            armU.importPose(i)
            self.updateRig(a["rig"], a["ctexn"], a["id"], a["obj"])
        return

    currPose = armU.exportPose()

    armU.rotate((0,0,0))
    armU.children[0].rotate((0,0,0))

    a["rig"].b0.getTransform()

    head = a['b1'].children[0].children[2]
    hpos = (np.array([0.15,0.18,0,1]) @ head.TM)[:3]
    d = np.array([cos(a["cr"]), a['vh'], sin(a["cr"])])
    shoulder = armU.TM[3,:3]
    targPos = shoulder + d

    handLen = 0.7 if a['id'] == 1 else 0.1
    doArmIK(armU, targPos, handLen)
    hand = armU.children[0].children[0]
    hand.rotate((-pi/6,0,0))


    a['grabPose'] = armU.exportPose()

    grabTime = time.time() - a['grab']
    if grabTime < grabTrans:
        i = a['rig'].interpTree(currPose, a['grabPose'], grabTime/grabTrans)
        armU.importPose(i)

    self.updateRig(a["rig"], a["ctexn"], a["id"], a["obj"])

    if a['grabSphere'] < 0:
        for i in range(len(self.srbs)):
            rb = self.srbs[i]
            if rb.disabled: continue
            if Phys.eucDist(rb.pos, targPos) < 0.5:
                rb.v *= 0
                rb.pos = targPos
                a['grabSphere'] = i
                break

    if a['grabSphere'] >= 0:
        rb = self.srbs[a['grabSphere']]
        if rb.disabled:
            a['grabSphere'] = -1
        else:
            rb.pos = targPos
